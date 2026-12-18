"""Local model artifact verification and deployment profile validation."""
from __future__ import annotations
from pathlib import Path
import hashlib
import re

def sha256_file(path:Path)->str:
    digest=hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):digest.update(chunk)
    return digest.hexdigest()

def verify_local_artifact(model_root:str,relative_path:str,expected_sha256:str)->dict:
    root=Path(model_root).resolve()
    candidate=(root/relative_path).resolve()
    if root not in candidate.parents and candidate!=root:
        raise ValueError("artifact path must remain inside model_root")
    if not candidate.is_file():return {"ready":False,"reason":"model_artifact_missing"}
    if not re.fullmatch(r"[0-9a-f]{64}",expected_sha256):
        raise ValueError("expected_sha256 must be a lowercase SHA-256 digest")
    actual=sha256_file(candidate)
    return {"ready":actual==expected_sha256,"expected_sha256":expected_sha256,
      "actual_sha256":actual,"reason":"verified" if actual==expected_sha256 else "checksum_mismatch"}

def deployment_gate(checks:dict)->dict:
    required={"artifact_verified","image_scanned","model_license_approved","access_controlled",
      "telemetry_configured","rollback_tested"}
    missing=sorted(key for key in required if checks.get(key) is not True)
    return {"ready_for_deployment":not missing,"missing_controls":missing,
      "deployment_claim":"not_authorized" if missing else "technical_controls_passed",
      "production_validation":"not_performed"}
