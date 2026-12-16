from project_37_interoperability.validators import (
    validate_fhir_resource, parse_hl7v2_message,
    validate_dhis2_payload, validate_echis_payload,
)

def test_valid_synthetic_patient_shape():
    assert validate_fhir_resource({"resourceType": "Patient", "id": "synthetic-001"})["valid"]

def test_observation_requires_patient_reference():
    result = validate_fhir_resource({"resourceType": "Observation", "status": "final", "code": {}})
    assert not result["valid"]
    assert any(e["path"] == "subject.reference" for e in result["errors"])

def test_rejects_unsupported_fhir_resource():
    assert not validate_fhir_resource({"resourceType": "MedicationRequest"})["valid"]

def test_parses_narrow_hl7_message():
    message = "MSH|^~\\&|SYNTH|SYNTH|DEMO|DEMO|20261215||ADT^A01|MSG1|P|2.5\rPID|1||SYNTH-PAT-001"
    result = parse_hl7v2_message(message)
    assert result["valid"]
    assert result["synthetic_patient_identifier"] == "SYNTH-PAT-001"

def test_rejects_missing_pid():
    try:
        parse_hl7v2_message("MSH|^~\\&|SYNTH|SYNTH|DEMO|DEMO|20261215||ADT^A01|MSG1|P|2.5")
        assert False, "Expected ValueError"
    except ValueError:
        pass

def test_dhis2_payload_shape():
    result = validate_dhis2_payload({
        "dataSet": "SYNTH-DS", "period": "202612", "orgUnit": "SYNTH-OU",
        "dataValues": [{"dataElement": "SYNTH-DE", "value": "12"}],
    })
    assert result["valid"]

def test_echis_mock_contract_only():
    payload = {
        "eventId": "synthetic-event-1", "eventType": "household_visit",
        "eventDate": "2026-12-15", "facilityCode": "SYNTH-FAC",
        "payloadVersion": "0.1",
    }
    assert validate_echis_payload(payload)["valid"]


def test_fhir_rejects_non_object_meta():
    result = validate_fhir_resource({"resourceType": "Patient", "id": "synthetic-002", "meta": []})
    assert not result["valid"]
    assert {"path": "meta", "code": "EXPECTED_OBJECT"} in result["errors"]


def test_hl7_rejects_unsupported_message_type():
    message = "MSH|^~\\\\&|SYNTH|SYNTH|DEMO|DEMO|20261215||ORM^O01|MSG2|P|2.5\\rPID|1||SYNTH-PAT-002"
    try:
        parse_hl7v2_message(message)
        assert False, "Expected ValueError"
    except ValueError as exc:
        assert "Only synthetic" in str(exc)


def test_dhis2_rejects_empty_values_and_reports_paths():
    result = validate_dhis2_payload({
        "dataSet": "SYNTH-DS", "period": "202612", "orgUnit": "SYNTH-OU",
        "dataValues": [{"dataElement": "", "value": None}],
    })
    assert not result["valid"]
    assert {e["path"] for e in result["errors"]} == {
        "dataValues[0].dataElement", "dataValues[0].value"
    }


def test_terminology_crosswalk_is_exact_and_never_guesses():
    from project_37_interoperability.terminology import map_local_code

    mapped = map_local_code("SYNTH-SBP")
    assert mapped["mapped"]
    assert mapped["target"]["system"] == "http://loinc.org"
    assert mapped["target"]["code"] == "8480-6"
    unknown = map_local_code("SYNTH-UNKNOWN")
    assert not unknown["mapped"]
    assert unknown["reason"] == "NO_EXACT_MAPPING"


def test_terminology_api_returns_exact_mapping_and_explicit_unmapped():
    from fastapi.testclient import TestClient
    from project_37_interoperability.main import app

    client = TestClient(app)
    mapped = client.post("/v1/terminology/map", json={"local_code": "SYNTH-SBP"})
    assert mapped.status_code == 200
    assert mapped.json()["mapped"] is True
    assert mapped.json()["target"]["code"] == "8480-6"

    unknown = client.post("/v1/terminology/map", json={"local_code": "UNKNOWN-CODE"})
    assert unknown.status_code == 200
    assert unknown.json()["mapped"] is False
