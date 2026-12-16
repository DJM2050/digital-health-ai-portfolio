from fastapi.testclient import TestClient
from project_17_echis_contracts.contracts import compatibility
from project_17_echis_contracts.validator import validate_event
from project_17_echis_contracts.service import ContractService
from project_17_echis_contracts.api import create_app
EVENT={"eventId":"SYNTH-EVENT-01","eventType":"household_visit","eventDate":"2026-12-16","facilityCode":"SYNTH-FAC-01","payloadVersion":"1.0.0","data":{"visitCount":1}}
def test_v1_contract_accepts_valid_mock_event():
 assert validate_event(EVENT,"1.0.0")["valid"]
def test_v2_required_source_system_and_payload_version_are_enforced():
 bad={**EVENT,"payloadVersion":"2.0.0"}
 result=validate_event(bad,"2.0.0")
 assert not result["valid"] and any(e["path"]=="sourceSystem" for e in result["errors"])
 good={**bad,"sourceSystem":"synthetic-mobile-app"}
 assert validate_event(good,"2.0.0")["valid"]
def test_unknown_fields_dates_and_event_types_rejected():
 bad={**EVENT,"eventDate":"not-a-date","extraField":"no","eventType":"unsupported"}
 result=validate_event(bad,"1.0.0")
 assert not result["valid"]
 assert {e["code"] for e in result["errors"]}>={"INVALID_ISO_DATE","UNDECLARED_FIELD","UNSUPPORTED_EVENT_TYPE"}
def test_compatibility_detects_optional_addition_and_breaking_required_field():
 assert compatibility("1.0.0","1.1.0")["classification"]=="backward-compatible"
 breaking=compatibility("1.1.0","2.0.0")
 assert not breaking["compatible"] and any(x["field"]=="sourceSystem" and x["breaking"] for x in breaking["changes"])
def test_event_ingest_is_idempotent_and_invalid_event_quarantined():
 s=ContractService(); first=s.ingest(EVENT,"1.0.0","gateway"); second=s.ingest(EVENT,"1.0.0","gateway")
 assert first["status"]=="accepted" and second["duplicate"]
 conflict=s.ingest({**EVENT,"data":{"visitCount":2}},"1.0.0","gateway")
 assert conflict["status"]=="quarantined" and conflict["validation"]["errors"][0]["code"]=="EVENT_ID_PAYLOAD_CONFLICT"
 bad=s.ingest({**EVENT,"eventType":"bad"},"1.0.0","gateway")
 assert bad["status"]=="quarantined" and s.list_errors()
def test_api_exposes_contract_versions_and_rejects_extra_fields():
 c=TestClient(create_app()); assert c.get("/health/live").json()["official_echis_schema"] is False
 assert len(c.get("/v1/contracts").json())==3
 assert c.get("/v1/compatibility?from_version=1.0.0&to_version=1.1.0").json()["compatible"]
 assert c.post("/v1/validate",json={"version":"1.0.0","payload":EVENT,"extra":True}).status_code==422
