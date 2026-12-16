import pytest
from fastapi.testclient import TestClient
from project_13_clinical_safety.engine import HazardRegister,SafetyError,rating
from project_13_clinical_safety.api import create_app
def setup_hazard(severity=4,likelihood=4):
 r=HazardRegister()
 r.create("HZ-001","Referral status ambiguity","A referral update is lost during intermittent connectivity","Delayed care escalation","HEWs and patients","offline sync adapter","author",["REQ-12"])
 r.assess("HZ-001","safety-analyst",severity,likelihood,"Synthetic tabletop assessment")
 return r
def add_verified(r):
 r.add_control("HZ-001","CTL-1","Persist referral updates and reconcile idempotently","preventive","engineer","safety-analyst")
 r.verify_control("HZ-001","CTL-1","independent-tester","pass","test-report://synthetic/referral-replay")
def test_risk_matrix_bands_and_invalid_values():
 assert rating(1,4)["band"]=="low"
 assert rating(2,3)["band"]=="moderate"
 assert rating(4,4)["band"]=="high"
 assert rating(5,5)["band"]=="critical"
 with pytest.raises(SafetyError): rating(0,3)
def test_hazard_identification_and_initial_residual_assessment():
 r=setup_hazard(); h=r.get("HZ-001")
 assert h["initial_risk"]["score"]==16 and h["residual_risk"]["band"]=="high"
 with pytest.raises(SafetyError): r.assess("HZ-001","analyst",6,2,"invalid")
def test_control_requires_independent_verification():
 r=setup_hazard()
 r.add_control("HZ-001","CTL-1","Retry safely","preventive","owner","analyst")
 with pytest.raises(SafetyError,match="cannot independently"): r.verify_control("HZ-001","CTL-1","owner","pass","evidence-ref")
 assert r.verify_control("HZ-001","CTL-1","reviewer","fail","failed-test")["controls"][0]["status"]=="failed"
def test_critical_risk_cannot_be_accepted_and_high_requires_committee():
 r=setup_hazard(5,5); add_verified(r)
 with pytest.raises(SafetyError,match="critical"): r.decide("HZ-001","reviewer","accept","safety_committee","exception","2099-01-01T00:00:00Z")
 r=setup_hazard(4,4); add_verified(r)
 with pytest.raises(SafetyError,match="safety_committee"): r.decide("HZ-001","reviewer","accept","safety_officer","accept","2099-01-01T00:00:00Z")
 with pytest.raises(SafetyError,match="cannot approve"): r.decide("HZ-001","author","accept","safety_committee","self approve","2099-01-01T00:00:00Z")
def test_moderate_risk_acceptance_requires_verified_control_and_expiry_then_close():
 r=setup_hazard(2,3); add_verified(r)
 with pytest.raises(SafetyError,match="expiry"): r.decide("HZ-001","safety-reviewer","accept","safety_officer","controlled and monitored","")
 h=r.decide("HZ-001","safety-reviewer","accept","safety_officer","Residual risk reviewed","2099-01-01T00:00:00Z")
 assert h["status"]=="accepted"
 assert r.close("HZ-001","release-owner","closure-ticket-123")["status"]=="closed"
def test_hash_chain_verifies_and_detects_tampering():
 r=setup_hazard(); add_verified(r)
 assert r.verify_audit_chain()
 r.events[0]["actor_id"]="tampered"
 assert not r.verify_audit_chain()
def test_api_strict_schema_and_workflow():
 c=TestClient(create_app())
 assert c.get("/health/live").json()["clinical_safety_validation"]=="not_performed"
 payload={"hazard_id":"H1","title":"Test","hazardous_situation":"Synthetic situation","harm":"Potential delay","affected_users":"HEWs","system_component":"sync","author_id":"author","extra":"reject"}
 assert c.post("/v1/hazards",json=payload).status_code==422
 payload.pop("extra"); assert c.post("/v1/hazards",json=payload).status_code==201
 assert c.post("/v1/hazards/H1/assess",json={"actor_id":"analyst","severity":2,"likelihood":2,"rationale":"synthetic"}).status_code==200
 assert c.get("/v1/audit/verify").json()["valid"] is True
