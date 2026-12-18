import hashlib
import pytest
from fastapi.testclient import TestClient
from project_58_model_deploy_ops.deployment import deployment_gate,verify_local_artifact
from project_58_model_deploy_ops.api import create_app

def test_artifact_checksum_verified_and_path_traversal_blocked(tmp_path):
    f=tmp_path/"weights.bin";f.write_bytes(b"model")
    digest=hashlib.sha256(b"model").hexdigest()
    assert verify_local_artifact(str(tmp_path),"weights.bin",digest)["ready"]
    with pytest.raises(ValueError):verify_local_artifact(str(tmp_path),"../outside",digest)

def test_deployment_gate_requires_all_controls():
    assert not deployment_gate({"artifact_verified":True})["ready_for_deployment"]
    checks={k:True for k in ["artifact_verified","image_scanned","model_license_approved","access_controlled","telemetry_configured","rollback_tested"]}
    assert deployment_gate(checks)["ready_for_deployment"]

def test_api_fails_ready_when_model_missing():
    client=TestClient(create_app())
    assert client.get("/health/live").status_code==200
    assert client.get("/health/ready").status_code==503
