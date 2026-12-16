import pytest
from fastapi.testclient import TestClient
from project_06_referral_coordination.engine import ReferralCoordinator,ReferralCoordinationError
from project_06_referral_coordination.api import create_app
T0="2026-03-01T09:00:00+03:00";T1="2026-03-02T09:00:00+03:00"
def setup(s):return s.register("SRC-REF-001","HEW-APP","FIC-001","HOSP-002",T0,T1)
def test_cross_facility_lifecycle_and_hash_chain(tmp_path):
 s=ReferralCoordinator(str(tmp_path/"x.db"));r=setup(s)
 r=s.transition(r["referral_id"],"acknowledged","facility-demo","facility_worker","HOSP-002",T0,1,"r-event-001")
 r=s.transition(r["referral_id"],"received","facility-demo","facility_worker","HOSP-002",T1,2,"r-event-002")
 r=s.transition(r["referral_id"],"counter_referral_sent","facility-demo","facility_worker","HOSP-002",T1,3,"r-event-003")
 r=s.transition(r["referral_id"],"closed","supervisor-demo","supervisor","HEW-APP",T1,4,"r-event-004")
 assert r["status"]=="closed" and s.verify(r["referral_id"]) and len(s.events(r["referral_id"]))==4
def test_destination_only_acknowledgement_and_counter_referral(tmp_path):
 s=ReferralCoordinator(str(tmp_path/"x.db"));r=setup(s)
 with pytest.raises(ReferralCoordinationError,match="only destination"):s.transition(r["referral_id"],"acknowledged","hew","hew","HEW-APP",T0,1,"r-event-101")
 r=s.transition(r["referral_id"],"acknowledged","facility","facility_worker","HOSP-002",T0,1,"r-event-102")
 r=s.transition(r["referral_id"],"received","facility","facility_worker","HOSP-002",T1,2,"r-event-103")
 with pytest.raises(ReferralCoordinationError,match="counter-referral"):s.transition(r["referral_id"],"counter_referral_sent","facility","facility_worker","HEW-APP",T1,3,"r-event-104")
def test_duplicate_external_referral_and_stale_version(tmp_path):
 s=ReferralCoordinator(str(tmp_path/"x.db"));r=setup(s)
 with pytest.raises(ReferralCoordinationError,match="already registered"):setup(s)
 with pytest.raises(ReferralCoordinationError,match="stale version"):s.transition(r["referral_id"],"acknowledged","facility","facility_worker","HOSP-002",T0,2,"r-event-201")
def test_overdue_and_reconciliation(tmp_path):
 s=ReferralCoordinator(str(tmp_path/"x.db"));r=setup(s)
 assert len(s.overdue("2026-03-03T09:00:00+03:00"))==1
 assert s.reconciliation()[0]["event_count"]==0
def test_api_health_and_create(tmp_path):
 c=TestClient(create_app(str(tmp_path/"api.db")))
 assert c.get("/health/live").json()["data_mode"]=="synthetic-only"
 r=c.post("/v1/referrals",json={"external_referral_id":"REF-API-001","source_system":"HEW-APP","source_facility":"FIC-001","destination_facility":"HOSP-002","created_at":T0,"due_at":T1})
 assert r.status_code==201 and c.get("/v1/reconciliation").json()["items"][0]["status"]=="issued"
