import pytest
from fastapi.testclient import TestClient
from project_04_child_health.engine import ChildHealthWorkflow,ChildWorkflowError
from project_04_child_health.api import create_app
T="2026-03-01T10:00:00+03:00"

def case(store):return store.create_case("SYN-CH-001","FIC-001")
def move(store,c,target,role,version,key):return store.transition(c["case_id"],target,"actor-demo",role,version,T,key)

def test_synthetic_identifier_required(tmp_path):
 s=ChildHealthWorkflow(str(tmp_path/"x.db"))
 with pytest.raises(ChildWorkflowError,match="SYN-CH-"):s.create_case("REAL-001","FIC-001")

def test_human_authorized_escalation_handoff_and_followup(tmp_path):
 s=ChildHealthWorkflow(str(tmp_path/"x.db")); c=case(s)
 c=move(s,c,"escalation_requested","hew",1,"child-escalate-001")
 c=move(s,c,"handed_off","facility_worker",2,"child-handoff-001")
 c=move(s,c,"follow_up_due","facility_worker",3,"child-followup-001")
 c=move(s,c,"closed","supervisor",4,"child-close-001")
 assert c["status"]=="closed" and c["version"]==5
 assert s.verify(c["case_id"]) and len(s.timeline(c["case_id"]))==4

def test_role_boundary_prevents_hew_from_closing_case(tmp_path):
 s=ChildHealthWorkflow(str(tmp_path/"x.db")); c=case(s)
 with pytest.raises(ChildWorkflowError,match="actor role"):move(s,c,"closed","hew",1,"child-close-002")

def test_stale_version_and_terminal_state(tmp_path):
 s=ChildHealthWorkflow(str(tmp_path/"x.db")); c=case(s)
 c=move(s,c,"follow_up_due","hew",1,"child-followup-002")
 with pytest.raises(ChildWorkflowError,match="stale version"):move(s,c,"closed","supervisor",1,"child-close-003")
 c=move(s,c,"closed","supervisor",2,"child-close-004")
 with pytest.raises(ChildWorkflowError,match="not allowed"):move(s,c,"follow_up_due","supervisor",3,"child-followup-003")

def test_event_idempotency_and_tamper_evidence(tmp_path):
 s=ChildHealthWorkflow(str(tmp_path/"x.db")); c=case(s)
 args=dict(case_id=c["case_id"],event_type="assessment_recorded",actor_id="hew-demo",actor_role="hew",occurred_at=T,event_key="child-event-001",reference_code="ASSESSMENT-LOGGED")
 a=s.record_event(**args); b=s.record_event(**args); assert a==b
 with s._db() as db:db.execute("UPDATE child_events SET actor_id='tampered' WHERE event_key='child-event-001'")
 assert not s.verify(c["case_id"])

def test_api_health_create_transition_and_timeline(tmp_path):
 client=TestClient(create_app(str(tmp_path/"api.db")))
 assert client.get("/health/live").json()["data_mode"]=="synthetic-only"
 created=client.post("/v1/cases",json={"synthetic_subject_id":"SYN-CH-API-01","facility_code":"FIC-001"})
 assert created.status_code==201; cid=created.json()["case_id"]
 response=client.post(f"/v1/cases/{cid}/transitions",headers={"Idempotency-Key":"child-api-event-001"},json={"target":"escalation_requested","actor_id":"hew-demo","actor_role":"hew","expected_version":1,"occurred_at":T})
 assert response.status_code==200 and response.json()["status"]=="escalation_requested"
 assert client.get(f"/v1/cases/{cid}/timeline").json()["integrity_verified"]
