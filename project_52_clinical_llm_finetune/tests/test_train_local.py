import json
import pytest
from project_52_clinical_llm_finetune.train_local import validate_training_jsonl

def row(source,target="synthetic answer",language="am",permission="permitted"):
    return {"source":source,"target":target,"language":language,"source_permission":permission}

def write(path,rows):
    path.write_text("\n".join(json.dumps(x,ensure_ascii=False) for x in rows)+"\n",encoding="utf-8")

def test_training_requires_local_model_and_license(tmp_path):
    model=tmp_path/"model";model.mkdir()
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[row("synthetic train question")]);write(valid,[row("synthetic validation question")])
    with pytest.raises(PermissionError):
        validate_training_jsonl(str(train),str(valid),str(model),False)

def test_unpermissioned_training_row_is_rejected(tmp_path):
    model=tmp_path/"model";model.mkdir()
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[row("train",permission="unknown")]);write(valid,[row("valid")])
    with pytest.raises(PermissionError):
        validate_training_jsonl(str(train),str(valid),str(model),True)

def test_train_validation_overlap_is_rejected(tmp_path):
    model=tmp_path/"model";model.mkdir()
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[row("same source")]);write(valid,[row("same source")])
    with pytest.raises(ValueError,match="leakage"):
        validate_training_jsonl(str(train),str(valid),str(model),True)

def test_valid_metadata_has_disjoint_split_and_local_model(tmp_path):
    model=tmp_path/"model";model.mkdir()
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[row("train in Amharic"),row("train Afaan Oromoo",language="om")])
    write(valid,[row("validation Tigrinya",language="ti")])
    result=validate_training_jsonl(str(train),str(valid),str(model),True)
    assert result["train_records"]==2
    assert result["validation_records"]==1
    assert result["train_validation_disjoint"] is True
    assert result["languages"]==["am","om","ti"]
