import json
import pytest
from project_52_clinical_llm_finetune.train_local import validate_training_jsonl

def test_training_input_requires_local_model_and_approved_license(tmp_path):
    model=tmp_path/"model";model.mkdir()
    data=tmp_path/"train.jsonl"
    data.write_text(json.dumps({"source":"synthetic question","target":"synthetic answer","language":"am","source_permission":"permitted"})+"\n")
    with pytest.raises(PermissionError):validate_training_jsonl(str(data),str(model),False)

def test_unpermissioned_training_row_is_rejected(tmp_path):
    model=tmp_path/"model";model.mkdir()
    data=tmp_path/"train.jsonl"
    data.write_text(json.dumps({"source":"x","target":"y","language":"am","source_permission":"unknown"})+"\n")
    with pytest.raises(PermissionError):validate_training_jsonl(str(data),str(model),True)

def test_training_manifest_validation_does_not_load_weights(tmp_path):
    model=tmp_path/"model";model.mkdir()
    data=tmp_path/"train.jsonl"
    data.write_text(json.dumps({"source":"synthetic source","target":"synthetic target","language":"om","source_permission":"permitted"})+"\n")
    result=validate_training_jsonl(str(data),str(model),True)
    assert result["records"]==1 and result["model_source"]=="local"
