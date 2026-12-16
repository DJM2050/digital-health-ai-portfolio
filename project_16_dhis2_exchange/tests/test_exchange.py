import pytest
from fastapi.testclient import TestClient
from project_16_dhis2_exchange.validator import validate_payload,reconcile
from project_16_dhis2_exchange.service import ExchangeService
from project_16_dhis2_exchange.api import create_app
VALID={"dataSet":"SYNTH-DS-MNCH-MONTHLY","period":"202612","orgUnit":"SYNTH-OU-001","dataValues":[{"dataElement":"SYNTH-DE-ANC1","value":"120"},{"dataElement":"SYNTH-DE-FACDEL","value":"42"}]}
def test_valid_mock_aggregate_and_metadata_snapshot():
 r=validate_payload(VALID); assert r["valid"] and r["metadata_version"]=="demo-2026.1"
def test_unknown_metadata_invalid_period_and_non_integer_rejected():
 p={**VALID,"dataSet":"unknown","period":"202613","orgUnit":"unknown","dataValues":[{"dataElement":"bad","value":"1.5"}]}
 r=validate_payload(p); assert not r["valid"]
 assert {"path":"period","code":"INVALID_MONTHLY_PERIOD"} in r["errors"]
def test_duplicate_values_and_wrong_dataset_membership_are_rejected():
 p={**VALID,"dataValues":[{"dataElement":"SYNTH-DE-ANC1","value":"1"},{"dataElement":"SYNTH-DE-ANC1","value":"2"}]}
 assert any(e["code"]=="DUPLICATE_DATA_VALUE_KEY" for e in validate_payload(p)["errors"])
 p={**VALID,"dataSet":"unknown-dataset"}
 assert not validate_payload(p)["valid"]
def test_import_idempotency_and_export_roundtrip():
 s=ExchangeService(); first=s.import_payload(VALID,"integrator"); second=s.import_payload(VALID,"integrator")
 assert first["status"]=="accepted" and second["duplicate"]
 out=s.export_payload(first["import_id"])
 assert out["payload"]==VALID
def test_rejected_payload_cannot_be_exported():
 s=ExchangeService(); bad=s.import_payload({**VALID,"period":"bad"},"integrator")
 assert bad["status"]=="rejected"
 with pytest.raises(ValueError,match="rejected"): s.export_payload(bad["import_id"])
def test_aggregate_reconciliation_reports_mismatches_and_extras():
 expected={"SYNTH-DE-ANC1|default":120,"SYNTH-DE-FACDEL|default":42}
 assert reconcile(VALID,expected)["matched"]
 diff=reconcile(VALID,{"SYNTH-DE-ANC1|default":121})
 assert not diff["matched"] and diff["differences"][0]["actual"]==120
def test_api_strict_contract_and_metadata():
 c=TestClient(create_app())
 assert c.get("/health/live").json()["live_dhis2_connection"] is False
 assert c.get("/v1/metadata").json()["metadata_version"]=="demo-2026.1"
 bad=c.post("/v1/import",json={"payload":VALID,"actor_id":"x","extra":True})
 assert bad.status_code==422
 good=c.post("/v1/import",json={"payload":VALID,"actor_id":"x"})
 assert good.status_code==201 and good.json()["status"]=="accepted"
 assert c.get("/v1/export/"+good.json()["import_id"]).status_code==200
