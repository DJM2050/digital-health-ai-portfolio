import pytest
from project_64_echis_integration.contract import CONTRACT_VERSION
from project_64_echis_integration.project17_bridge import adapt_to_project17,validate_against_project17

def event(**updates):
    value={"event_id":"evt-bridge-01","contract_version":CONTRACT_VERSION,"event_type":"household_visit",
      "occurred_at":"2026-01-01T10:00:00Z","source_system":"synthetic-client",
      "idempotency_key":"synthetic-key-01","data":{"facility_code":"SYN-FAC-01","synthetic":True}}
    value.update(updates);return value

def test_project64_adapts_and_validates_against_existing_project17_v2_contract():
    result=validate_against_project17(event())
    assert result["status"]=="valid"
    payload=result["adapted_payload"]
    assert payload["facilityCode"]=="SYN-FAC-01"
    assert payload["payloadVersion"]=="2.0.0"

def test_project17_bridge_requires_facility_mapping():
    with pytest.raises(ValueError,match="facility_code"):
        adapt_to_project17(event(data={"synthetic":True}))

def test_unsupported_project17_event_type_is_rejected_by_contract():
    result=validate_against_project17(event(event_type="service_contact"))
    assert result["status"]=="rejected"
