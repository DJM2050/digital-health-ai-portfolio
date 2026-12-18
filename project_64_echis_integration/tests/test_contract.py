from fastapi.testclient import TestClient
from project_64_echis_integration.contract import CONTRACT_VERSION,SQLiteEventStore,to_fhir_parameters,validate_event
from project_64_echis_integration.api import create_app

def event(**extra):
    value={"event_id":"e1","contract_version":CONTRACT_VERSION,"event_type":"household_visit",
      "occurred_at":"2026-01-01T10:00:00Z","source_system":"synthetic",
      "idempotency_key":"key-1","data":{"synthetic":True}}
    value.update(extra);return value

def test_validation_and_generic_fhir_envelope():
    value=event()
    assert validate_event(value)==[]
    fhir=to_fhir_parameters(value)
    assert fhir["resourceType"]=="Parameters"

def test_idempotent_replay_and_changed_payload_conflict():
    store=SQLiteEventStore()
    assert store.ingest(event())["status"]=="accepted"
    assert store.ingest(event())["status"]=="replayed"
    assert store.ingest(event(data={"synthetic":False}))["status"]=="conflict"
    assert store.count()==1
    store.close()

def test_invalid_or_wrong_version_event_is_rejected():
    assert validate_event(event(contract_version="official-v1"))
    assert validate_event(event(occurred_at="2026-01-01T10:00:00"))
    assert validate_event(["not","an","object"])

def test_api_discloses_mock_contract_status():
    client=TestClient(create_app())
    assert client.get("/health/live").json()["official_echis_contract"] is False
    assert client.post("/v1/events",json=event()).json()["status"]=="accepted"

def test_sqlite_store_survives_restart_and_never_creates_duplicates(tmp_path):
    database=tmp_path/"events.sqlite"
    store=SQLiteEventStore(str(database))
    first=store.ingest(event())
    assert first["status"]=="accepted" and first["durable"] is True
    store.close()
    recovered=SQLiteEventStore(str(database))
    assert recovered.count()==1
    assert recovered.get_by_id("e1")["data"]=={"synthetic":True}
    assert recovered.ingest(event())["status"]=="replayed"
    assert recovered.count()==1
    recovered.close()

def test_event_id_cannot_be_reused_with_different_key(tmp_path):
    store=SQLiteEventStore(str(tmp_path/"events.sqlite"))
    assert store.ingest(event())["status"]=="accepted"
    duplicate=event(idempotency_key="different-key")
    assert store.ingest(duplicate)=={"status":"conflict","reason":"event_id_already_exists"}
    store.close()

def test_default_api_store_isolated_in_memory_unless_explicitly_configured(monkeypatch):
    monkeypatch.delenv("PROJECT64_EVENT_DATABASE",raising=False)
    client=TestClient(create_app())
    assert client.get("/health/live").json()["event_store"]=="sqlite"
    assert client.app.state.store.database_path==":memory:"



def test_event_rejects_non_string_type_and_oversized_payload():
    assert any("unsupported event_type" in error for error in validate_event(event(event_type=["household_visit"])))
    large = event(data={"synthetic": True, "payload": "x" * (1024 * 1024)})
    assert any("byte limit" in error for error in validate_event(large))


def test_event_rejects_non_json_serializable_values():
    invalid = event(data={"not_json": object()})
    assert any("JSON-serializable" in error for error in validate_event(invalid))
