import pytest
from project_56_health_ml_data_pipeline.pipeline import build_manifest,split_by_speaker

def row(i,speaker):
    return {"record_id":f"r{i}","modality":"audio","language":"am","source_reference":"fixture",
      "permission_status":"approved","content_sha256":f"{i+1:064x}","speaker_id":speaker}

def test_manifest_tracks_provenance_and_excludes_payloads():
    result=build_manifest([row(1,"a"),row(2,"b")])
    assert result["payloads_included"] is False
    assert result["permission_status"]=="all_approved"

def test_duplicate_hash_is_rejected():
    a=row(1,"a");b=row(2,"b");b["content_sha256"]=a["content_sha256"]
    with pytest.raises(ValueError,match="duplicate content digest"):build_manifest([a,b])

def test_speaker_split_is_disjoint():
    result=split_by_speaker([row(i,f"speaker-{i}") for i in range(60)])
    train={x["speaker_id"] for x in result["train"]};test={x["speaker_id"] for x in result["test"]}
    assert train.isdisjoint(test) and result["speaker_disjoint"]

def test_unapproved_source_is_rejected():
    item=row(1,"speaker");item["permission_status"]="unknown"
    with pytest.raises(ValueError,match="permission"):build_manifest([item])
