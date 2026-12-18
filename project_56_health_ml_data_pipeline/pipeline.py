"""Dataset manifest validation, duplicate detection and leakage-aware splits."""
from __future__ import annotations
import hashlib
import json
from collections import defaultdict

def validate_record(record:dict)->list[str]:
    errors=[]
    for key in ("record_id","modality","language","source_reference","permission_status","content_sha256"):
        if not record.get(key):errors.append(f"{key} is required")
    if record.get("modality") not in {"text","audio"}:errors.append("modality must be text or audio")
    if record.get("permission_status")!="approved":errors.append("source permission must be approved")
    digest=record.get("content_sha256","")
    if len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):
        errors.append("content_sha256 must be a lowercase SHA-256 digest")
    if record.get("modality")=="audio" and not record.get("speaker_id"):
        errors.append("audio records require speaker_id for speaker-disjoint splits")
    return errors

def build_manifest(records:list[dict])->dict:
    errors=[];seen_ids=set();seen_hashes=set()
    for i,record in enumerate(records):
        errors.extend([f"record[{i}]: {e}" for e in validate_record(record)])
        if record.get("record_id") in seen_ids:errors.append(f"record[{i}]: duplicate record_id")
        seen_ids.add(record.get("record_id"))
        if record.get("content_sha256") in seen_hashes:errors.append(f"record[{i}]: duplicate content digest; deduplicate before training")
        seen_hashes.add(record.get("content_sha256"))
    if errors:raise ValueError("; ".join(errors))
    canonical=json.dumps(sorted(records,key=lambda r:r["record_id"]),sort_keys=True,separators=(",",":"))
    return {"record_count":len(records),"modalities":sorted({r["modality"] for r in records}),
      "languages":sorted({r["language"] for r in records}),
      "manifest_sha256":hashlib.sha256(canonical.encode()).hexdigest(),
      "permission_status":"all_approved","payloads_included":False}

def split_by_speaker(records:list[dict],holdout_modulus:int=5)->dict:
    if holdout_modulus<2:raise ValueError("holdout_modulus must be at least 2")
    grouped=defaultdict(list)
    for record in records:grouped[record.get("speaker_id") or record["record_id"]].append(record)
    train=[];test=[]
    for speaker,items in grouped.items():
        bucket=int(hashlib.sha256(speaker.encode()).hexdigest()[:8],16)%holdout_modulus
        (test if bucket==0 else train).extend(items)
    if not train or not test:raise ValueError("speaker hash split produced an empty partition; add more independent speakers")
    a={x.get("speaker_id") or x["record_id"] for x in train}
    b={x.get("speaker_id") or x["record_id"] for x in test}
    if a & b:raise AssertionError("speaker leakage detected")
    return {"train":train,"test":test,"train_count":len(train),"test_count":len(test),
      "split_method":"deterministic speaker SHA-256 holdout","speaker_disjoint":True}
