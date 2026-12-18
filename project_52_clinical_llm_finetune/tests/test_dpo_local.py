import json
import pytest
from project_52_clinical_llm_finetune.dpo_local import validate_preference_splits

def pair(prompt,language="am",role="language_reviewer",scope="non_clinical_information",
         source_permission="permitted",preference_permission="approved",review_status="approved"):
    return {"prompt":prompt,"chosen":"Safe preferred answer.","rejected":"Less useful alternative.",
      "language":language,"source_permission":source_permission,"preference_permission":preference_permission,
      "review_status":review_status,"reviewer_id":"reviewer-01","reviewer_role":role,
      "approval_reference":"synthetic-review-ticket","source_reference":"synthetic-pair-source","task_scope":scope}

def write(path,rows):
    path.write_text("\n".join(json.dumps(x,ensure_ascii=False) for x in rows)+"\n",encoding="utf-8")

def test_dpo_requires_local_model_and_approved_license(tmp_path):
    model=tmp_path/"model";model.mkdir()
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[pair("train prompt")]);write(valid,[pair("validation prompt")])
    with pytest.raises(PermissionError):validate_preference_splits(str(train),str(valid),str(model),False)

def test_clinical_preferences_require_clinical_reviewer(tmp_path):
    model=tmp_path/"model";model.mkdir()
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[pair("clinical prompt",scope="clinical",role="language_reviewer")])
    write(valid,[pair("validation prompt")])
    with pytest.raises(PermissionError,match="qualified clinical reviewer"):
        validate_preference_splits(str(train),str(valid),str(model),True)

def test_unapproved_source_or_preference_rights_are_rejected(tmp_path):
    model=tmp_path/"model";model.mkdir()
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[pair("train",preference_permission="pending")]);write(valid,[pair("validation")])
    with pytest.raises(PermissionError):validate_preference_splits(str(train),str(valid),str(model),True)

def test_prompt_leakage_is_rejected_even_with_different_answer_pairs(tmp_path):
    model=tmp_path/"model";model.mkdir()
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[pair("same prompt")]);other=pair("same prompt");other["chosen"]="Different choice"
    write(valid,[other])
    with pytest.raises(ValueError,match="prompt leakage"):
        validate_preference_splits(str(train),str(valid),str(model),True)

def test_valid_preferences_have_rights_review_and_split_provenance(tmp_path):
    model=tmp_path/"model";model.mkdir()
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[pair("train am",language="am")]);write(valid,[pair("validation om",language="om")])
    result=validate_preference_splits(str(train),str(valid),str(model),True)
    assert result["train_pairs"]==1 and result["validation_pairs"]==1
    assert result["rights_status"]=="all_approved"
    assert result["train_validation_disjoint"] is True
