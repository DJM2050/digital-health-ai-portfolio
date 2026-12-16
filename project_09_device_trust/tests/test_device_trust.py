import pytest
from fastapi.testclient import TestClient
from project_09_device_trust.engine import DeviceTrustService, TrustError
from project_09_device_trust.api import create_app
KEY="a"*64; KEY2="b"*64
def enrolled():
 s=DeviceTrustService(); s.enroll("dev-01","worker-01","android",KEY,"1.2.3")
 s.record_attestation("dev-01","test-verifier","assertion-001",True)
 return s
def test_pending_device_cannot_open_session():
 s=DeviceTrustService(); s.enroll("d","a","android",KEY,"1")
 with pytest.raises(TrustError,match="not trusted"): s.issue_session("d","a",KEY)
def test_binding_and_attestation_required():
 s=DeviceTrustService(); s.enroll("d","a","android",KEY,"1")
 with pytest.raises(TrustError): s.record_attestation("d","v","ref",False)
 with pytest.raises(TrustError): s.issue_session("d","a",KEY)
 s=enrolled()
 with pytest.raises(TrustError,match="binding"): s.issue_session("dev-01","other",KEY)
def test_refresh_rotation_and_replay_revokes_session():
 s=enrolled(); issued=s.issue_session("dev-01","worker-01",KEY)
 rotated=s.refresh(issued["session_id"],issued["refresh_token"],"dev-01",KEY)
 assert rotated["refresh_token"]!=issued["refresh_token"]
 with pytest.raises(TrustError,match="reuse"): s.refresh(issued["session_id"],issued["refresh_token"],"dev-01",KEY)
 assert s.public_session(issued["session_id"])["status"]=="revoked"
def test_logout_and_lost_device_revoke_all_sessions():
 s=enrolled(); one=s.issue_session("dev-01","worker-01",KEY); two=s.issue_session("dev-01","worker-01",KEY)
 assert s.logout(one["session_id"])["status"]=="revoked"
 result=s.mark_lost("dev-01","worker-01","lost_device")
 assert result["sessions_revoked"]==1
 assert s.public_device("dev-01")["status"]=="lost"
 assert s.public_session(two["session_id"])["status"]=="revoked"
def test_key_rotation_invalidates_sessions_and_requires_reattestation():
 s=enrolled(); issued=s.issue_session("dev-01","worker-01",KEY)
 with pytest.raises(TrustError): s.rotate_key("dev-01","worker-01",False,KEY2)
 result=s.rotate_key("dev-01","worker-01",True,KEY2)
 assert result["sessions_revoked"]==1
 with pytest.raises(TrustError): s.issue_session("dev-01","worker-01",KEY2)
 s.record_attestation("dev-01","verifier","assertion-002",True)
 assert s.issue_session("dev-01","worker-01",KEY2)["session_id"]
def test_api_exposes_no_attestation_shortcut_and_health():
 c=TestClient(create_app())
 assert c.get("/health/live").json()["attestation"]=="external-verifier-required"
 r=c.post("/v1/devices",json={"device_id":"d","actor_id":"a","platform":"android","key_thumbprint":KEY,"app_version":"1","attestation":"verified"})
 assert r.status_code==422
 r=c.post("/v1/devices",json={"device_id":"d","actor_id":"a","platform":"android","key_thumbprint":KEY,"app_version":"1"})
 assert r.status_code==201
 assert c.post("/v1/sessions",json={"device_id":"d","actor_id":"a","key_thumbprint":KEY}).status_code==409
