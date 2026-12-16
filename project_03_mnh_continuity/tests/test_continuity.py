import pytest
from fastapi.testclient import TestClient
from project_03_mnh_continuity.engine import ContinuityError, ContinuityStore
from project_03_mnh_continuity.api import create_app

T0="2026-01-01T09:00:00+03:00"
T1="2026-01-02T09:00:00+03:00"


def make_case(store):
    return store.create_case(synthetic_subject_id="SYN-MNH-0001", facility_code="FIC-001")


def test_case_requires_synthetic_subject_identifier(tmp_path):
    store=ContinuityStore(str(tmp_path/"db.sqlite"))
    with pytest.raises(ContinuityError, match="SYN-"):
        store.create_case(synthetic_subject_id="REAL-PATIENT-1", facility_code="FIC-001")


def test_continuity_timeline_and_hash_chain(tmp_path):
    store=ContinuityStore(str(tmp_path/"db.sqlite")); case=make_case(store)
    for n,kind in enumerate(["antenatal_contact_recorded","birth_event_recorded","postnatal_contact_recorded","newborn_contact_recorded"]):
        store.record_event(case_id=case["case_id"],event_type=kind,occurred_at=T0,actor_id="hew-demo",actor_role="hew",event_key=f"mnh-event-{n:03}")
    timeline=store.timeline(case["case_id"])
    assert len(timeline)==4 and store.verify_timeline(case["case_id"])


def test_referral_lifecycle_and_role_boundary(tmp_path):
    store=ContinuityStore(str(tmp_path/"db.sqlite")); case=make_case(store)
    referral=store.issue_referral(case_id=case["case_id"],destination_code="FAC-002",reason_code="DEMO-REFERRAL",
        actor_id="hew-demo",actor_role="hew",occurred_at=T0,event_key="referral-issue-001")
    with pytest.raises(ContinuityError, match="only receiving"):
        store.transition_referral(referral_id=referral["referral_id"],target="acknowledged",actor_id="hew-demo",
            actor_role="hew",expected_version=1,occurred_at=T1,event_key="referral-ack-001")
    referral=store.transition_referral(referral_id=referral["referral_id"],target="acknowledged",actor_id="facility-demo",
        actor_role="facility_worker",expected_version=1,occurred_at=T1,event_key="referral-ack-002")
    referral=store.transition_referral(referral_id=referral["referral_id"],target="completed",actor_id="facility-demo",
        actor_role="facility_worker",expected_version=2,occurred_at=T1,event_key="referral-done-001")
    assert referral["status"]=="completed" and referral["version"]==3


def test_referral_stale_version_and_terminal_state(tmp_path):
    store=ContinuityStore(str(tmp_path/"db.sqlite")); case=make_case(store)
    ref=store.issue_referral(case_id=case["case_id"],destination_code="FAC-002",reason_code="DEMO",
        actor_id="hew-demo",actor_role="hew",occurred_at=T0,event_key="ref-issue-001")
    store.transition_referral(referral_id=ref["referral_id"],target="cancelled",actor_id="sup-demo",actor_role="supervisor",
        expected_version=1,occurred_at=T1,event_key="ref-cancel-001")
    with pytest.raises(ContinuityError):
        store.transition_referral(referral_id=ref["referral_id"],target="completed",actor_id="sup-demo",actor_role="supervisor",
            expected_version=1,occurred_at=T1,event_key="ref-done-001")


def test_event_idempotency_replay_and_tamper_detection(tmp_path):
    store=ContinuityStore(str(tmp_path/"db.sqlite")); case=make_case(store)
    a=store.record_event(case_id=case["case_id"],event_type="follow_up_recorded",occurred_at=T0,
        actor_id="hew-demo",actor_role="hew",event_key="followup-event-001")
    b=store.record_event(case_id=case["case_id"],event_type="follow_up_recorded",occurred_at=T0,
        actor_id="hew-demo",actor_role="hew",event_key="followup-event-001")
    assert a==b and len(store.timeline(case["case_id"]))==1
    with store._connect() as db:
        db.execute("UPDATE events SET actor_id='tampered' WHERE event_key='followup-event-001'")
    assert not store.verify_timeline(case["case_id"])


def test_api_case_referral_and_timeline(tmp_path):
    client=TestClient(create_app(str(tmp_path/"api.sqlite")))
    assert client.get("/health/live").json()["data_mode"]=="synthetic-only"
    case=client.post("/v1/cases",json={"synthetic_subject_id":"SYN-API-001","facility_code":"FIC-001"})
    assert case.status_code==201
    cid=case.json()["case_id"]
    event=client.post(f"/v1/cases/{cid}/events",headers={"Idempotency-Key":"api-event-001"},
        json={"event_type":"antenatal_contact_recorded","occurred_at":T0,"actor_id":"hew-demo","actor_role":"hew"})
    assert event.status_code==201
    timeline=client.get(f"/v1/cases/{cid}/timeline")
    assert timeline.status_code==200 and timeline.json()["integrity_verified"]


def test_event_key_cannot_be_reused_for_different_event(tmp_path):
    store=ContinuityStore(str(tmp_path/"db.sqlite")); case=make_case(store)
    store.record_event(case_id=case["case_id"],event_type="follow_up_recorded",occurred_at=T0,
        actor_id="hew-demo",actor_role="hew",event_key="same-event-key-001")
    with pytest.raises(ContinuityError, match="different event request"):
        store.record_event(case_id=case["case_id"],event_type="birth_event_recorded",occurred_at=T1,
            actor_id="hew-demo",actor_role="hew",event_key="same-event-key-001")


def test_referral_issue_replay_returns_same_referral(tmp_path):
    store=ContinuityStore(str(tmp_path/"db.sqlite")); case=make_case(store)
    args=dict(case_id=case["case_id"],destination_code="FAC-002",reason_code="DEMO-REFERRAL",
        actor_id="hew-demo",actor_role="hew",occurred_at=T0,event_key="same-referral-key-001")
    first=store.issue_referral(**args)
    replay=store.issue_referral(**args)
    assert first["referral_id"] == replay["referral_id"]
    assert first["version"] == replay["version"] == 1
    assert len(store.timeline(case["case_id"])) == 1
