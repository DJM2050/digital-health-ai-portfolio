import pytest
from fastapi.testclient import TestClient
from project_15_hl7_fhir_mapping.mapper import map_message
from project_15_hl7_fhir_mapping.service import ReconciliationService,ReconciliationError
from project_15_hl7_fhir_mapping.api import create_app
ORU="MSH|^~\\&|SYNTH|SYNTH|DEMO|DEMO|20261216||ORU^R01|MSG-001|P|2.5\rPID|1||SYNTH-P-001\rOBX|1|NM|8480-6^Systolic blood pressure^LN||120|mmHg|||N|||F\rOBX|2|ST|SYNTH-NOTE^Observation note^SYNTH||No acute concern||||||F"
ADT="MSH|^~\\&|SYNTH|SYNTH|DEMO|DEMO|20261216||ADT^A01|MSG-002|P|2.5\rPID|1||SYNTH-P-002"
def test_oru_maps_patient_observations_and_field_provenance():
 r=map_message(ORU)
 assert r["status"]=="mapped" and r["mapped_observation_count"]==2
 entries=r["bundle"]["entry"]
 assert entries[0]["resource"]["resourceType"]=="Patient"
 obs=entries[1]["resource"]
 assert obs["valueQuantity"]["value"]==120 and obs["status"]=="final"
 assert obs["code"]["coding"][0]["system"]=="http://loinc.org"
 assert any(p["source_field"]=="OBX-5" and p["target_path"]=="Observation.value[x]" for p in r["field_provenance"])
def test_adt_maps_patient_only():
 r=map_message(ADT)
 assert r["status"]=="mapped" and len(r["bundle"]["entry"])==1
def test_invalid_numeric_observation_is_quarantined_in_error_queue():
 msg=ORU.replace("|120|mmHg","|not-a-number|mmHg")
 s=ReconciliationService(); r=s.process(msg,"integration-service")
 assert r["status"]=="rejected" and r["error_id"]
 assert s.list_errors("open")[0]["errors"][0]["code"]=="INVALID_NUMERIC_VALUE"
def test_idempotent_message_processing_and_error_resolution():
 s=ReconciliationService(); first=s.process(ORU,"worker"); second=s.process(ORU,"worker")
 assert first["reconciliation_id"]==second["reconciliation_id"] and second["duplicate"] is True
 bad=s.process(ORU.replace("|120|mmHg","|bad|mmHg"),"worker")
 assert s.resolve_error(bad["error_id"],"reviewer","Corrected source message requested")["status"]=="resolved"
 with pytest.raises(ReconciliationError,match="not open"): s.resolve_error(bad["error_id"],"reviewer","duplicate")
def test_api_strict_schema_mapping_and_error_queue():
 c=TestClient(create_app())
 assert c.get("/health/live").json()["mapping_version"]=="1.0.0"
 assert c.post("/v1/reconciliations",json={"message":ORU,"actor_id":"worker","unexpected":"x"}).status_code==422
 result=c.post("/v1/reconciliations",json={"message":ORU,"actor_id":"worker"})
 assert result.status_code==201 and result.json()["status"]=="mapped"
 assert c.get("/v1/reconciliations/"+result.json()["reconciliation_id"]).status_code==200
