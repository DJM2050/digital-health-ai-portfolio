import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from project_07_supervisor_console.engine import SnapshotError,build_console
from project_07_supervisor_console.api import create_app
FIXTURE=Path(__file__).parents[1]/"fixtures"/"synthetic_snapshot.json"; AS_OF="2026-12-16T12:00:00Z"
def data(): return json.loads(FIXTURE.read_text(encoding="utf-8"))
def test_aggregates():
 s=build_console(data(),as_of=AS_OF)["summary"]
 assert (s["tasks_total"],s["tasks_open"],s["tasks_overdue"])==(4,3,2)
 assert (s["referrals_open"],s["referrals_overdue"])==(2,1)
 assert s["pending_sync_items"]==11 and (s["exceptions_open"],s["exceptions_high_or_critical"])==(2,1)
def test_filters():
 s=build_console(data(),as_of=AS_OF,region="Central",facility="FAC-ADD-01")["summary"]
 assert (s["tasks_total"],s["devices_total"],s["pending_sync_items"])==(2,1,4)
def test_terminal_task_not_overdue():
 r=build_console(data(),as_of=AS_OF); assert all(x["task_id"]!="TASK-1004" for x in r["overdue_tasks"])
def test_invalid_status_and_timezone_rejected():
 d=data(); d["tasks"][0]["status"]="clinical_urgent"
 with pytest.raises(SnapshotError): build_console(d,as_of=AS_OF)
 d=data(); d["generated_at"]="2026-12-15T16:00:00"
 with pytest.raises(SnapshotError): build_console(d,as_of=AS_OF)
def test_api_ingest_and_filter():
 c=TestClient(create_app()); assert c.get("/health/live").json()["data_mode"]=="synthetic-only"; assert c.get("/v1/console").status_code==409
 assert c.post("/v1/snapshots",json=data()).status_code==202
 r=c.get("/v1/console",params={"as_of":AS_OF,"region":"West"}).json()
 assert r["summary"]["tasks_total"]==2 and r["summary"]["pending_sync_items"]==7
def test_api_rejects_unknown_fields():
 d=data(); d["patient_records"]=[]
 assert TestClient(create_app()).post("/v1/snapshots",json=d).status_code==422
