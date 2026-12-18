from fastapi.testclient import TestClient
from project_64_echis_integration.contract import CONTRACT_VERSION,InMemoryEventStore,to_fhir_parameters,validate_event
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
    store=InMemoryEventStore()
    assert store.ingest(event())["status"]=="accepted"
    assert store.ingest(event())["status"]=="replayed"
    assert store.ingest(event(data={"synthetic":False}))["status"]=="conflict"
    assert store.count()==1

def test_invalid_or_wrong_version_event_is_rejected():
    assert validate_event(event(contract_version="official-v1"))

def test_api_discloses_mock_contract_status():
    client=TestClient(create_app())
    assert client.get("/health/live").json()["official_echis_contract"] is False
    assert client.post("/v1/events",json=event()).json()["status"]=="accepted"
