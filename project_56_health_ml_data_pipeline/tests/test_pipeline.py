import pytest
from project_56_health_ml_data_pipeline.pipeline import build_manifest,split_by_speaker

def row(i,speaker):
    return {"record_id":f"r{i}","modality":"audio","language":"am","source_reference":"fixture",
      "permission_status":"approved","content_sha256":f"{i+1:064x}","speaker_id":speaker,
      "license_id":"synthetic-fixture","rights_status":"approved","consent_status":"granted",
      "annotation_status":"reviewed"}

def test_manifest_tracks_rights_consent_annotation_and_excludes_payloads():
    result=build_manifest([row(1,"a"),row(2,"b")])
    assert result["payloads_included"] is False
    assert result["permission_status"]=="all_approved"
    assert result["rights_status"]=="all_approved"
    assert result["consent_status"]=="documented_for_all"
    assert result["supervised_training_eligible"] is True

def test_duplicate_hash_is_rejected():
    a=row(1,"a");b=row(2,"b");b["content_sha256"]=a["content_sha256"]
    with pytest.raises(ValueError,match="duplicate content digest"): build_manifest([a,b])

def test_speaker_split_is_disjoint():
    result=split_by_speaker([row(i,f"speaker-{i}") for i in range(60)])
    train={x["speaker_id"] for x in result["train"]};test={x["speaker_id"] for x in result["test"]}
    assert train.isdisjoint(test) and result["speaker_disjoint"]

def test_unapproved_source_rights_or_missing_consent_is_rejected():
    for field,value in [("permission_status","unknown"),("rights_status","unknown"),("consent_status","unknown")]:
        item=row(1,"speaker");item[field]=value
        with pytest.raises(ValueError): build_manifest([item])

def test_unreviewed_annotations_are_not_supervised_training_ready():
    item=row(1,"speaker");item["annotation_status"]="unreviewed"
    result=build_manifest([item])
    assert result["supervised_training_eligible"] is False

def test_small_corpus_split_falls_back_without_group_leakage():
    records=[row(i,f"speaker-{i}") for i in range(2)]
    result=split_by_speaker(records,holdout_modulus=1000000)
    train={x["speaker_id"] for x in result["train"]};test={x["speaker_id"] for x in result["test"]}
    assert train and test and train.isdisjoint(test)

def test_single_group_cannot_be_split():
    with pytest.raises(ValueError,match="two independent"):
        split_by_speaker([row(1,"same"),row(2,"same")])
