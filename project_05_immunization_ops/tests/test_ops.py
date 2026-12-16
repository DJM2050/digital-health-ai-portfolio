import pytest
from fastapi.testclient import TestClient
from project_05_immunization_ops.engine import ImmunizationOps,ImmunizationOpsError
from project_05_immunization_ops.api import create_app

def setup(store):
 p=store.register_profile("SYNTHETIC-LOCAL-PROFILE",1,"DEMO-APPROVED-SOURCE-001","demo-program-owner","2026-01-01",["DOSE-CODE-A","DOSE-CODE-B"])
 s=store.create_session(p["profile_id"],"FIC-001","2026-02-01",2)
 return p,s

def test_profile_requires_approval_metadata(tmp_path):
 s=ImmunizationOps(str(tmp_path/"x.db"))
 with pytest.raises(ImmunizationOpsError,match="approver"):s.register_profile("P",1,"","","2026-01-01",["A"])

def test_session_booking_attendance_and_missed_queue(tmp_path):
 s=ImmunizationOps(str(tmp_path/"x.db"));p,session=setup(s)
 a=s.book(session["session_id"],"SYN-IMM-001","DOSE-CODE-A","2026-02-01")
 b=s.book(session["session_id"],"SYN-IMM-002","DOSE-CODE-A","2026-02-01")
 s.attendance(a["appointment_id"],"missed");s.attendance(b["appointment_id"],"attended")
 assert len(s.missed_workqueue("2026-02-02"))==1
 assert s.indicators()["attended"]==1 and s.indicators()["missed"]==1

def test_capacity_and_duplicate_booking_are_enforced(tmp_path):
 s=ImmunizationOps(str(tmp_path/"x.db"));p,session=setup(s)
 s.book(session["session_id"],"SYN-IMM-001","DOSE-CODE-A","2026-02-01")
 with pytest.raises(ImmunizationOpsError,match="duplicate"):s.book(session["session_id"],"SYN-IMM-001","DOSE-CODE-A","2026-02-01")
 s.book(session["session_id"],"SYN-IMM-002","DOSE-CODE-A","2026-02-01")
 with pytest.raises(ImmunizationOpsError,match="capacity"):s.book(session["session_id"],"SYN-IMM-003","DOSE-CODE-A","2026-02-01")

def test_profile_code_must_be_configured_and_effective(tmp_path):
 s=ImmunizationOps(str(tmp_path/"x.db"));p,session=setup(s)
 with pytest.raises(ImmunizationOpsError,match="not in"):s.book(session["session_id"],"SYN-IMM-001","UNLISTED","2026-02-01")
 with pytest.raises(ImmunizationOpsError,match="not yet effective"):s.create_session(p["profile_id"],"FIC-001","2025-12-31",1)

def test_api_health_profile_session_and_indicators(tmp_path):
 c=TestClient(create_app(str(tmp_path/"api.db")))
 assert c.get("/health/live").json()["data_mode"]=="synthetic-only"
 p=c.post("/v1/profiles",json={"profile_code":"SYNTH-PROFILE","version":1,"source_reference":"DEMO-REF-01","approved_by":"demo-owner","effective_from":"2026-01-01","event_codes":["CODE-A"]})
 assert p.status_code==201
 s=c.post("/v1/sessions",json={"profile_id":p.json()["profile_id"],"facility_code":"FIC-001","session_date":"2026-02-01","capacity":1})
 assert s.status_code==201 and c.get("/v1/indicators").json()["sessions"]==1
