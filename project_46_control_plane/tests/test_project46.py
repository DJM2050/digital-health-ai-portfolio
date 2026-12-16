import pytest
from fastapi.testclient import TestClient
from project_46_control_plane.api import app,store
from project_46_control_plane.store import OperationsStore
client=TestClient(app)
def setup_function():
    with store.connect() as c:
        c.execute("DELETE FROM audit"); c.execute("DELETE FROM incidents"); c.execute("DELETE FROM telemetry_batches")
def sample_events():
    return [{"service":"sync-api","status_code":503 if i%3==0 else 200,"latency_ms":1500 if i%4==0 else 100,"timestamp":f"2026-12-15T10:00:{i:02d}Z","correlation_id":f"c-{i}"} for i in range(20)]
def ingest(key="batch-001"):
    return client.post("/v1/telemetry/batches",headers={"Idempotency-Key":key},json={"events":sample_events()})
def test_ingest_and_replay_are_idempotent():
    assert ingest().json()["created"]>=1
    assert ingest().json()["batch_replayed"] is True
def test_alert_dedup_updates_active_incident():
    ingest("one"); before=client.get("/v1/incidents").json()["items"][0]
    ingest("two"); after=client.get("/v1/incidents").json()["items"][0]
    assert after["incident_id"]==before["incident_id"] and after["occurrence_count"]==before["occurrence_count"]+1
def test_lifecycle_and_audit():
    ingest(); item=client.get("/v1/incidents").json()["items"][0]
    ack=client.post(f"/v1/incidents/{item['incident_id']}/transitions",json={"action":"acknowledge","actor":"operator","expected_version":item["version"],"owner":"operator"})
    assert ack.status_code==200 and ack.json()["status"]=="acknowledged"
    done=client.post(f"/v1/incidents/{item['incident_id']}/transitions",json={"action":"resolve","actor":"operator","expected_version":ack.json()["version"],"note":"Reviewed and recovered."})
    assert done.status_code==200 and done.json()["status"]=="resolved"
    assert [x["action"] for x in client.get(f"/v1/incidents/{item['incident_id']}/audit").json()["items"]]==["created","acknowledge","resolve"]
def test_optimistic_concurrency_returns_409():
    ingest(); item=client.get("/v1/incidents").json()["items"][0]; url=f"/v1/incidents/{item['incident_id']}/transitions"
    assert client.post(url,json={"action":"acknowledge","actor":"a","expected_version":item["version"]}).status_code==200
    assert client.post(url,json={"action":"acknowledge","actor":"b","expected_version":item["version"]}).status_code==409
def test_resolution_note_required():
    ingest(); item=client.get("/v1/incidents").json()["items"][0]
    assert client.post(f"/v1/incidents/{item['incident_id']}/transitions",json={"action":"resolve","actor":"a","expected_version":item["version"]}).status_code==422
def test_rejects_patient_fields():
    response=client.post("/v1/telemetry/batches",json={"events":[{"service":"api","status_code":200,"latency_ms":1,"timestamp":"now","patient_id":"x"}]})
    assert response.status_code==422
def test_prometheus_metrics():
    ingest(); assert "project46_incidents_open" in client.get("/metrics").text
def test_sqlite_persistence(tmp_path):
    db=str(tmp_path/"ops.db"); a=OperationsStore(db)
    from project_45_observability.engine import assess
    a.ingest("persist",assess(sample_events())); assert OperationsStore(db).count_active()>=1
