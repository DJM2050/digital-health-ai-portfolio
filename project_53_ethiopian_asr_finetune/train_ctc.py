"""Optional local-only CTC ASR fine-tuning for Wav2Vec2/MMS-compatible checkpoints.

This module requires user-supplied licensed audio, transcripts and local model
weights. It is not a Whisper/SeamlessM4T trainer and is never executed in CI.
"""
from __future__ import annotations
from pathlib import Path
import hashlib
import json
from project_53_ethiopian_asr_finetune.speech import word_error_counts, character_error_counts

LANGUAGES={"am","om","ti"}

def _load_manifest(path:str,split_name:str)->list[dict]:
    file=Path(path)
    if not file.is_file():raise FileNotFoundError(f"{split_name} manifest not found")
    rows=[]
    for line_no,line in enumerate(file.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip():continue
        try:row=json.loads(line)
        except json.JSONDecodeError as exc:raise ValueError(f"{split_name} manifest JSON error on line {line_no}") from exc
        required=("audio_path","text","language","speaker_id","consent_status","source_permission")
        for key in required:
            if not isinstance(row.get(key),str) or not row[key].strip():
                raise ValueError(f"{split_name} line {line_no}: {key} is required")
        if row["language"] not in LANGUAGES:raise ValueError(f"{split_name} line {line_no}: unsupported language")
        if row["consent_status"]!="approved" or row["source_permission"]!="permitted":
            raise PermissionError(f"{split_name} line {line_no}: audio/transcript permission not approved")
        audio=Path(row["audio_path"])
        if not audio.is_file():raise FileNotFoundError(f"{split_name} line {line_no}: local audio file not found")
        digest=hashlib.sha256(audio.read_bytes()).hexdigest()
        if row.get("audio_sha256") and row["audio_sha256"]!=digest:
            raise ValueError(f"{split_name} line {line_no}: audio checksum mismatch")
        row["audio_sha256"]=digest
        rows.append(row)
    if not rows:raise ValueError(f"{split_name} manifest is empty")
    return rows

def validate_ctc_manifests(train_path:str,validation_path:str,model_dir:str,
                           model_license_approved:bool)->dict:
    model=Path(model_dir)
    if not model.is_dir():raise FileNotFoundError("local ASR checkpoint directory is required; remote download disabled")
    if not model_license_approved:raise PermissionError("ASR model licence must be reviewed and approved")
    train=_load_manifest(train_path,"training")
    validation=_load_manifest(validation_path,"validation")
    train_speakers={x["speaker_id"] for x in train}
    valid_speakers={x["speaker_id"] for x in validation}
    if train_speakers & valid_speakers:
        raise ValueError("speaker leakage detected across training and validation manifests")
    train_audio={x["audio_sha256"] for x in train}
    valid_audio={x["audio_sha256"] for x in validation}
    if train_audio & valid_audio:raise ValueError("audio asset leakage detected across train and validation")
    return {"train_records":len(train),"validation_records":len(validation),
      "languages":sorted({x["language"] for x in train+validation}),
      "train_speakers":len(train_speakers),"validation_speakers":len(valid_speakers),
      "speaker_disjoint":True,"audio_disjoint":True,"model_source":"local",
      "permission_status":"all_approved"}

def train_local_ctc(train_path:str,validation_path:str,model_dir:str,output_dir:str,
                    model_license_approved:bool=False,max_duration_seconds:float=30.0)->dict:
    audit=validate_ctc_manifests(train_path,validation_path,model_dir,model_license_approved)
    try:
        import numpy as np
        import torch
        from datasets import Audio,Dataset,DatasetDict
        from transformers import AutoConfig,AutoModelForCTC,AutoProcessor,Trainer,TrainingArguments
    except ImportError as exc:
        raise RuntimeError("install project53 optional training dependencies; CI does not download models or audio") from exc
    config=AutoConfig.from_pretrained(model_dir,local_files_only=True)
    if not getattr(config,"vocab_size",None):
        raise ValueError("local checkpoint is not a compatible CTC model with a vocabulary")
    processor=AutoProcessor.from_pretrained(model_dir,local_files_only=True)
    model=AutoModelForCTC.from_pretrained(model_dir,local_files_only=True)
    if hasattr(model,"freeze_feature_encoder"):model.freeze_feature_encoder()
    train_rows=_load_manifest(train_path,"training")
    valid_rows=_load_manifest(validation_path,"validation")
    dataset=DatasetDict({
        "train":Dataset.from_list(train_rows),
        "validation":Dataset.from_list(valid_rows),
    }).cast_column("audio_path",Audio(sampling_rate=16000))

    def prepare(example):
        audio=example["audio_path"]
        if len(audio["array"])/16000>max_duration_seconds:
            raise ValueError("audio exceeds configured max_duration_seconds")
        inputs=processor(audio["array"],sampling_rate=16000)
        inputs["labels"]=processor.tokenizer(example["text"]).input_ids
        return inputs
    remove_columns=dataset["train"].column_names
    tokenized=dataset.map(prepare,remove_columns=remove_columns)

    class CTCDataCollator:
        def __call__(self,features):
            inputs=[{"input_values":x["input_values"]} for x in features]
            batch=processor.feature_extractor.pad(inputs,padding=True,return_tensors="pt")
            labels=[{"input_ids":x["labels"]} for x in features]
            label_batch=processor.tokenizer.pad(labels,padding=True,return_tensors="pt")
            batch["labels"]=label_batch["input_ids"].masked_fill(label_batch["attention_mask"].ne(1),-100)
            return batch

    def compute_metrics(pred):
        pred_ids=np.argmax(pred.predictions,axis=-1)
        label_ids=pred.label_ids.copy()
        label_ids[label_ids==-100]=processor.tokenizer.pad_token_id
        hypotheses=processor.batch_decode(pred_ids)
        references=processor.batch_decode(label_ids,group_tokens=False)
        word_errors=word_units=char_errors=char_units=0
        for reference,hypothesis in zip(references,hypotheses):
            e,u=word_error_counts(reference,hypothesis);word_errors+=e;word_units+=u
            e,u=character_error_counts(reference,hypothesis);char_errors+=e;char_units+=u
        return {"wer":word_errors/max(1,word_units),"cer":char_errors/max(1,char_units)}

    import inspect
    params=inspect.signature(TrainingArguments.__init__).parameters
    eval_key="eval_strategy" if "eval_strategy" in params else "evaluation_strategy"
    args_kwargs={
        "output_dir":output_dir,"per_device_train_batch_size":1,
        "per_device_eval_batch_size":1,"gradient_accumulation_steps":8,
        "num_train_epochs":1,"learning_rate":3e-4,"logging_steps":10,
        "save_strategy":"epoch","load_best_model_at_end":True,
        "metric_for_best_model":"wer","greater_is_better":False,
        "report_to":[],"fp16":torch.cuda.is_available(),
        "gradient_checkpointing":True,"save_safetensors":True}
    args_kwargs[eval_key]="epoch"
    args=TrainingArguments(**args_kwargs)
    trainer=Trainer(model=model,args=args,train_dataset=tokenized["train"],
        eval_dataset=tokenized["validation"],data_collator=CTCDataCollator(),
        compute_metrics=compute_metrics)
    trainer.train()
    metrics=trainer.evaluate()
    model.save_pretrained(output_dir,safe_serialization=True)
    processor.save_pretrained(output_dir)
    return {**audit,"model_source":model_dir,"training_completed":True,
      "training_objective":"CTC","evaluation_metrics":metrics,
      "clinical_validation":"not_performed","model_family_scope":"Wav2Vec2/MMS-compatible CTC only"}

if __name__=="__main__":
    raise SystemExit("Call train_local_ctc with separate licensed/consented manifests and a compatible local CTC checkpoint.")
