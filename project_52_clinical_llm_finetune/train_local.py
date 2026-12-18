"""Optional local-only SFT handoff to Project 27's PEFT trainer.

The trainer requires user-supplied local weights and permissioned JSONL rows with
source/target/language/source_permission fields. No model is downloaded here.
"""
from __future__ import annotations
import json
from pathlib import Path

def validate_training_jsonl(dataset_path:str,model_dir:str,model_license_approved:bool)->dict:
    path=Path(dataset_path);model=Path(model_dir)
    if not path.is_file():raise FileNotFoundError("training JSONL file not found")
    if not model.is_dir():raise FileNotFoundError("base model must already exist in a local directory")
    if not model_license_approved:raise PermissionError("base model license must be reviewed and approved")
    records=[]
    for line_no,line in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip():continue
        try:row=json.loads(line)
        except json.JSONDecodeError as exc:raise ValueError(f"invalid JSON on line {line_no}") from exc
        for key in ("source","target","language","source_permission"):
            if not row.get(key):raise ValueError(f"line {line_no}: {key} is required")
        if row["source_permission"]!="permitted":raise PermissionError(f"line {line_no}: dataset record is not permissioned")
        if row["language"] not in {"en","am","om","ti"}:raise ValueError(f"line {line_no}: unsupported language")
        records.append(row)
    if not records:raise ValueError("training dataset is empty")
    return {"records":len(records),"languages":sorted({r["language"] for r in records}),
      "training_data_permission":"all_permitted","model_source":"local"}

def train_local_sft(dataset_path:str,model_dir:str,output_dir:str,model_license_approved:bool=False)->dict:
    audit=validate_training_jsonl(dataset_path,model_dir,model_license_approved)
    from project_27_low_resource_adaptation.train_peft import train
    result=train(dataset_path,model_dir,output_dir)
    return {**audit,**result,"objective":"SFT","clinical_validation":"not_performed"}

if __name__=="__main__":
    raise SystemExit("Call train_local_sft with an approved local checkpoint and licensed dataset; CI never trains or downloads models.")
