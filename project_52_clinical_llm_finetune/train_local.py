"""Local-only, architecture-aware supervised fine-tuning handoff.

Supports decoder-only causal LMs (Llama/Mistral/Qwen/Gemma families) and
encoder-decoder seq2seq models. Optional 4-bit QLoRA requires compatible CUDA
hardware, bitsandbytes and a licensed local checkpoint. No downloads occur.
"""
from __future__ import annotations
import hashlib
import inspect
import json
from pathlib import Path

def _read_jsonl(path: str, label: str) -> list[dict]:
    file=Path(path)
    if not file.is_file():
        raise FileNotFoundError(f"{label} JSONL file not found: {file}")
    rows=[]
    for line_no,line in enumerate(file.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip():
            continue
        try:
            row=json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{label} JSONL invalid on line {line_no}") from exc
        for key in ("source","target","language","source_permission"):
            if not isinstance(row.get(key),str) or not row[key].strip():
                raise ValueError(f"{label} line {line_no}: {key} is required")
        if row["source_permission"]!="permitted":
            raise PermissionError(f"{label} line {line_no}: record is not permissioned")
        if row["language"] not in {"en","am","om","ti"}:
            raise ValueError(f"{label} line {line_no}: unsupported language")
        rows.append(row)
    if not rows:
        raise ValueError(f"{label} dataset is empty")
    return rows

def _row_digest(row: dict) -> str:
    value="\0".join(row[k].strip() for k in ("source","target","language"))
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def validate_training_jsonl(train_path: str, validation_path: str, model_dir: str,
                            model_license_approved: bool) -> dict:
    model=Path(model_dir)
    if not model.is_dir():
        raise FileNotFoundError("base model must already exist in a local directory")
    if not model_license_approved:
        raise PermissionError("base model licence must be reviewed and approved")
    train_rows=_read_jsonl(train_path,"training")
    validation_rows=_read_jsonl(validation_path,"validation")
    overlap={_row_digest(x) for x in train_rows}&{_row_digest(x) for x in validation_rows}
    if overlap:
        raise ValueError(f"train/validation leakage detected for {len(overlap)} records")
    languages=sorted({r["language"] for r in train_rows+validation_rows})
    return {"train_records":len(train_rows),"validation_records":len(validation_rows),
      "languages":languages,"training_data_permission":"all_permitted","model_source":"local",
      "train_manifest_sha256":hashlib.sha256(Path(train_path).read_bytes()).hexdigest(),
      "validation_manifest_sha256":hashlib.sha256(Path(validation_path).read_bytes()).hexdigest(),
      "train_validation_disjoint":True}

def _target_modules(model) -> list[str]:
    names={name.rsplit(".",1)[-1] for name,_ in model.named_modules()}
    candidates=("q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj",
                "query_key_value","c_attn","c_proj","q","v")
    chosen=[name for name in candidates if name in names]
    if not chosen:
        raise ValueError("no supported attention/MLP projection modules found; inspect model architecture before PEFT")
    return chosen

def train_local_sft(train_path: str, validation_path: str, model_dir: str,
                    output_dir: str, model_license_approved: bool=False,
                    model_license_reference: str|None=None,
                    use_qlora: bool=False, max_length: int=1024) -> dict:
    if not model_license_reference or not model_license_reference.strip():
        raise ValueError("model_license_reference is required for training provenance")
    if max_length < 32:
        raise ValueError("max_length must be at least 32 tokens")
    audit=validate_training_jsonl(train_path,validation_path,model_dir,model_license_approved)
    try:
        from datasets import load_dataset
        from transformers import (AutoConfig,AutoTokenizer,AutoModelForCausalLM,
            AutoModelForSeq2SeqLM,DataCollatorForSeq2Seq,Trainer,TrainingArguments)
        from peft import LoraConfig,TaskType,get_peft_model,prepare_model_for_kbit_training
    except ImportError as exc:
        raise RuntimeError("install the optional pinned PEFT training dependencies; CI never downloads models") from exc

    config=AutoConfig.from_pretrained(model_dir,local_files_only=True)
    is_encoder_decoder=bool(getattr(config,"is_encoder_decoder",False))
    tokenizer=AutoTokenizer.from_pretrained(model_dir,local_files_only=True)
    if tokenizer.pad_token is None:
        if tokenizer.eos_token is None:
            raise ValueError("tokenizer must define an EOS or PAD token")
        tokenizer.pad_token=tokenizer.eos_token
    tokenizer.padding_side="right"

    import torch
    model_kwargs={"local_files_only":True}
    if use_qlora:
        if not torch.cuda.is_available():
            raise RuntimeError("QLoRA requires a compatible CUDA device; use LoRA or provision approved GPU capacity")
        try:
            from transformers import BitsAndBytesConfig
            import bitsandbytes  # noqa: F401
        except ImportError as exc:
            raise RuntimeError("QLoRA requires compatible bitsandbytes and Transformers builds") from exc
        compute_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        model_kwargs["quantization_config"]=BitsAndBytesConfig(
            load_in_4bit=True,bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=compute_dtype,bnb_4bit_use_double_quant=True)
    model_class=AutoModelForSeq2SeqLM if is_encoder_decoder else AutoModelForCausalLM
    model=model_class.from_pretrained(model_dir,**model_kwargs)
    if use_qlora:
        model=prepare_model_for_kbit_training(model)
    targets=_target_modules(model)
    task_type=TaskType.SEQ_2_SEQ_LM if is_encoder_decoder else TaskType.CAUSAL_LM
    adapter=LoraConfig(task_type=task_type,r=8,lora_alpha=16,lora_dropout=0.05,
                       target_modules=targets,bias="none")
    model=get_peft_model(model,adapter)
    if hasattr(model,"config") and hasattr(model.config,"use_cache"):
        model.config.use_cache=False
    if hasattr(model,"print_trainable_parameters"):
        model.print_trainable_parameters()

    dataset=load_dataset("json",data_files={"train":train_path,"validation":validation_path})
    if is_encoder_decoder:
        def encode(batch):
            source=tokenizer(batch["source"],truncation=True,max_length=max_length)
            target=tokenizer(text_target=batch["target"],truncation=True,max_length=min(256,max_length))
            source["labels"]=target["input_ids"]
            return source
    else:
        if not tokenizer.eos_token:
            raise ValueError("decoder-only SFT requires an EOS token for target termination")
        def encode(batch):
            results={"input_ids":[],"attention_mask":[],"labels":[]}
            for prompt,target in zip(batch["source"],batch["target"]):
                prefix=str(prompt).rstrip()+"\n"
                full=prefix+str(target).strip()+tokenizer.eos_token
                encoded=tokenizer(full,truncation=True,max_length=max_length)
                prefix_ids=tokenizer(prefix,truncation=True,max_length=max_length)["input_ids"]
                labels=list(encoded["input_ids"])
                mask=min(len(prefix_ids),len(labels))
                if mask>=len(labels):
                    raise ValueError("prompt consumes the entire token budget; increase max_length or shorten the source")
                labels[:mask]=[-100]*mask
                results["input_ids"].append(encoded["input_ids"])
                results["attention_mask"].append(encoded["attention_mask"])
                results["labels"].append(labels)
            return results
    tokenized=dataset.map(encode,batched=True,remove_columns=dataset["train"].column_names)
    collator=DataCollatorForSeq2Seq(tokenizer=tokenizer,model=model,padding=True)
    cuda=torch.cuda.is_available()
    training_kwargs={
        "output_dir":output_dir,"per_device_train_batch_size":1,
        "per_device_eval_batch_size":1,"gradient_accumulation_steps":4,
        "num_train_epochs":1,"learning_rate":2e-4,"logging_steps":10,
        "save_strategy":"epoch","load_best_model_at_end":True,
        "metric_for_best_model":"eval_loss","greater_is_better":False,
        "report_to":[],"fp16":cuda and not torch.cuda.is_bf16_supported(),
        "bf16":cuda and torch.cuda.is_bf16_supported(),"gradient_checkpointing":True,
        "save_safetensors":True}
    training_kwargs["eval_strategy" if "eval_strategy" in inspect.signature(TrainingArguments.__init__).parameters else "evaluation_strategy"]="epoch"
    args=TrainingArguments(**training_kwargs)
    trainer=Trainer(model=model,args=args,train_dataset=tokenized["train"],
                    eval_dataset=tokenized["validation"],data_collator=collator)
    trainer.train()
    metrics=trainer.evaluate()
    model.save_pretrained(output_dir,safe_serialization=True)
    tokenizer.save_pretrained(output_dir)
    config_path=Path(model_dir)/"config.json"
    provenance={**audit,"output_dir":output_dir,"base_model":model_dir,
      "base_model_config_sha256":hashlib.sha256(config_path.read_bytes()).hexdigest() if config_path.is_file() else None,
      "model_license_approved":True,"model_license_reference":model_license_reference,
      "architecture":"seq2seq" if is_encoder_decoder else "causal_lm",
      "objective":"SFT","adapter":"QLoRA" if use_qlora else "LoRA",
      "target_modules":targets,"training_completed":True,"evaluation_metrics":metrics,
      "clinical_validation":"not_performed"}
    Path(output_dir).mkdir(parents=True,exist_ok=True)
    (Path(output_dir)/"training-provenance.json").write_text(
        json.dumps(provenance,indent=2,ensure_ascii=False)+"\\n",encoding="utf-8")
    return provenance

if __name__=="__main__":
    raise SystemExit("Use train_local_sft with separate approved train/validation JSONL files and a licensed local checkpoint.")
