"""Local-only Direct Preference Optimization (DPO) training handoff.

This is offline preference optimization, not online PPO/RLHF with a reward model.
It requires separately consented/licensed preference pairs and reviewer evidence.
Only decoder-only causal LMs are supported by this entry point.
"""
from __future__ import annotations
import hashlib
import inspect
import json
from pathlib import Path

LANGUAGES={"en","am","om","ti"}
REVIEW_ROLES={"qualified_clinical_reviewer","language_reviewer","domain_reviewer","safety_reviewer"}

def _read_preferences(path:str,label:str)->list[dict]:
    file=Path(path)
    if not file.is_file():raise FileNotFoundError(f"{label} preference JSONL not found")
    rows=[]
    for line_no,line in enumerate(file.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip():continue
        try:row=json.loads(line)
        except json.JSONDecodeError as exc:raise ValueError(f"{label} invalid JSON on line {line_no}") from exc
        required=("prompt","chosen","rejected","language","source_permission","preference_permission",
                  "review_status","reviewer_id","reviewer_role","approval_reference","source_reference","task_scope")
        for key in required:
            if not isinstance(row.get(key),str) or not row[key].strip():
                raise ValueError(f"{label} line {line_no}: {key} is required")
        if row["language"] not in LANGUAGES:raise ValueError(f"{label} line {line_no}: unsupported language")
        if row["source_permission"]!="permitted" or row["preference_permission"]!="approved":
            raise PermissionError(f"{label} line {line_no}: source and preference rights must both be approved")
        if row["review_status"]!="approved" or row["reviewer_role"] not in REVIEW_ROLES:
            raise PermissionError(f"{label} line {line_no}: approved qualified reviewer evidence is required")
        if row["task_scope"]=="clinical" and row["reviewer_role"]!="qualified_clinical_reviewer":
            raise PermissionError(f"{label} line {line_no}: clinical preference pairs require a qualified clinical reviewer")
        if row["chosen"].strip()==row["rejected"].strip():
            raise ValueError(f"{label} line {line_no}: chosen and rejected responses must differ")
        rows.append(row)
    if not rows:raise ValueError(f"{label} preference dataset is empty")
    return rows

def _fingerprint(row:dict)->str:
    values=[row[k].strip() for k in ("prompt","chosen","rejected","language")]
    return hashlib.sha256("\0".join(values).encode("utf-8")).hexdigest()

def validate_preference_splits(train_path:str,validation_path:str,model_dir:str,
                               model_license_approved:bool)->dict:
    model=Path(model_dir)
    if not model.is_dir():raise FileNotFoundError("base model must be present in a local directory")
    if not model_license_approved:raise PermissionError("base model licence must be reviewed and approved")
    train=_read_preferences(train_path,"training")
    validation=_read_preferences(validation_path,"validation")
    train_ids={_fingerprint(x) for x in train}
    valid_ids={_fingerprint(x) for x in validation}
    if train_ids & valid_ids:raise ValueError("preference pair leakage detected across train and validation")
    train_prompts={hashlib.sha256(x["prompt"].strip().encode()).hexdigest() for x in train}
    valid_prompts={hashlib.sha256(x["prompt"].strip().encode()).hexdigest() for x in validation}
    if train_prompts & valid_prompts:raise ValueError("prompt leakage detected across train and validation")
    return {"train_pairs":len(train),"validation_pairs":len(validation),
      "languages":sorted({x["language"] for x in train+validation}),
      "review_roles":sorted({x["reviewer_role"] for x in train+validation}),
      "preference_sources":sorted({x["source_reference"] for x in train+validation}),
      "rights_status":"all_approved","review_status":"all_approved",
      "train_validation_disjoint":True,
      "train_manifest_sha256":hashlib.sha256(Path(train_path).read_bytes()).hexdigest(),
      "validation_manifest_sha256":hashlib.sha256(Path(validation_path).read_bytes()).hexdigest()}

def train_local_dpo(train_path:str,validation_path:str,model_dir:str,output_dir:str,
                    model_license_approved:bool=False,model_license_reference:str|None=None,
                    beta:float=0.1,use_qlora:bool=False,max_length:int=1024)->dict:
    if not model_license_reference or not model_license_reference.strip():
        raise ValueError("model_license_reference is required")
    if beta<=0 or max_length<32:raise ValueError("beta must be positive and max_length at least 32")
    audit=validate_preference_splits(train_path,validation_path,model_dir,model_license_approved)
    try:
        import torch
        from datasets import Dataset
        from transformers import AutoConfig,AutoTokenizer,AutoModelForCausalLM,BitsAndBytesConfig
        from peft import LoraConfig,TaskType,get_peft_model,prepare_model_for_kbit_training
        from trl import DPOConfig,DPOTrainer
    except ImportError as exc:
        raise RuntimeError("install the optional pinned DPO training stack; CI never downloads models") from exc

    config=AutoConfig.from_pretrained(model_dir,local_files_only=True)
    if getattr(config,"is_encoder_decoder",False):
        raise ValueError("this DPO entry point supports decoder-only causal models only")
    tokenizer=AutoTokenizer.from_pretrained(model_dir,local_files_only=True)
    if tokenizer.pad_token is None:
        if not tokenizer.eos_token:raise ValueError("tokenizer must define EOS or PAD token")
        tokenizer.pad_token=tokenizer.eos_token
    kwargs={"local_files_only":True}
    if use_qlora:
        if not torch.cuda.is_available():raise RuntimeError("QLoRA DPO requires compatible CUDA hardware")
        dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        kwargs["quantization_config"]=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=dtype,bnb_4bit_use_double_quant=True)
        kwargs["device_map"]="auto"
    model=AutoModelForCausalLM.from_pretrained(model_dir,**kwargs)
    if use_qlora:model=prepare_model_for_kbit_training(model)
    from project_52_clinical_llm_finetune.train_local import _target_modules
    adapter=LoraConfig(task_type=TaskType.CAUSAL_LM,r=8,lora_alpha=16,lora_dropout=0.05,
        target_modules=_target_modules(model),bias="none")
    model=get_peft_model(model,adapter)
    if hasattr(model,"config") and hasattr(model.config,"use_cache"):model.config.use_cache=False

    train_rows=_read_preferences(train_path,"training")
    valid_rows=_read_preferences(validation_path,"validation")
    columns=("prompt","chosen","rejected")
    train_dataset=Dataset.from_list([{k:r[k] for k in columns} for r in train_rows])
    valid_dataset=Dataset.from_list([{k:r[k] for k in columns} for r in valid_rows])
    dpo_kwargs={"output_dir":output_dir,"beta":beta,"max_length":max_length,
        "max_prompt_length":min(512,max_length-1),"per_device_train_batch_size":1,
        "per_device_eval_batch_size":1,"gradient_accumulation_steps":4,
        "num_train_epochs":1,"learning_rate":5e-6,"logging_steps":10,
        "save_strategy":"epoch","load_best_model_at_end":True,
        "metric_for_best_model":"eval_loss","greater_is_better":False,
        "report_to":[],"fp16":torch.cuda.is_available() and not torch.cuda.is_bf16_supported(),
        "bf16":torch.cuda.is_available() and torch.cuda.is_bf16_supported(),
        "save_safetensors":True}
    dpo_params=inspect.signature(DPOConfig.__init__).parameters
    dpo_kwargs={k:v for k,v in dpo_kwargs.items() if k in dpo_params}
    dpo_kwargs["eval_strategy" if "eval_strategy" in dpo_params else "evaluation_strategy"]="epoch"
    args=DPOConfig(**dpo_kwargs)
    trainer_params=inspect.signature(DPOTrainer.__init__).parameters
    trainer_kwargs={"model":model,"args":args,"train_dataset":train_dataset,"eval_dataset":valid_dataset}
    trainer_kwargs["processing_class" if "processing_class" in trainer_params else "tokenizer"]=tokenizer
    trainer=DPOTrainer(**trainer_kwargs)
    trainer.train()
    metrics=trainer.evaluate()
    trainer.save_model(output_dir)
    tokenizer.save_pretrained(output_dir)
    provenance={**audit,"base_model":model_dir,"model_license_reference":model_license_reference,
      "objective":"DPO","beta":beta,"adapter":"QLoRA" if use_qlora else "LoRA",
      "training_completed":True,"evaluation_metrics":metrics,
      "online_rlhf_or_ppo":False,"clinical_validation":"not_performed"}
    Path(output_dir).mkdir(parents=True,exist_ok=True)
    (Path(output_dir)/"dpo-provenance.json").write_text(json.dumps(provenance,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return provenance

if __name__=="__main__":
    raise SystemExit("Call train_local_dpo with local model and separately reviewed preference pair manifests.")
