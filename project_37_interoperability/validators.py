"""Narrow, explicit validators for synthetic interoperability examples."""
from typing import Any

def _result(errors: list[dict[str, str]]) -> dict[str, Any]:
    return {"valid": not errors, "errors": errors}

def validate_fhir_resource(resource: dict[str, Any]) -> dict[str, Any]:
    errors: list[dict[str, str]] = []
    resource_type = resource.get("resourceType")
    if resource_type not in {"Patient", "Observation"}:
        errors.append({"path": "resourceType", "code": "UNSUPPORTED_RESOURCE_TYPE"})
        return _result(errors)
    if resource.get("meta") is not None and not isinstance(resource["meta"], dict):
        errors.append({"path": "meta", "code": "EXPECTED_OBJECT"})
    if resource_type == "Patient":
        if not isinstance(resource.get("id"), str) or not resource["id"].strip():
            errors.append({"path": "id", "code": "REQUIRED_NONEMPTY_STRING"})
    if resource_type == "Observation":
        if resource.get("status") not in {"registered", "preliminary", "final", "amended", "corrected"}:
            errors.append({"path": "status", "code": "INVALID_OR_MISSING_STATUS"})
        if not isinstance(resource.get("code"), dict):
            errors.append({"path": "code", "code": "REQUIRED_OBJECT"})
        if not isinstance(resource.get("subject"), dict) or not str(resource.get("subject", {}).get("reference", "")).startswith("Patient/"):
            errors.append({"path": "subject.reference", "code": "EXPECTED_PATIENT_REFERENCE"})
    return _result(errors)

def parse_hl7v2_message(message: str) -> dict[str, Any]:
    lines = [line.strip("\r") for line in message.strip().splitlines() if line.strip("\r")]
    if not lines or not lines[0].startswith("MSH|"):
        raise ValueError("Message must begin with an MSH segment.")
    fields = lines[0].split("|")
    if len(fields) < 9:
        raise ValueError("MSH segment is incomplete for this demonstration.")
    message_type = fields[8]
    if message_type not in {"ADT^A01", "ADT^A04", "ORU^R01"}:
        raise ValueError("Only synthetic ADT^A01, ADT^A04 and ORU^R01 messages are supported.")
    segments = {}
    for line in lines:
        parts = line.split("|")
        segments.setdefault(parts[0], []).append(parts)
    if "PID" not in segments:
        raise ValueError("A PID segment is required.")
    pid = segments["PID"][0]
    patient_identifier = pid[3] if len(pid) > 3 else ""
    if not patient_identifier:
        raise ValueError("PID-3 patient identifier is required.")
    observations = []
    for obx in segments.get("OBX", []):
        observations.append({
            "status": "preliminary",
            "code": {"text": obx[3] if len(obx) > 3 else "unspecified"},
            "value": obx[5] if len(obx) > 5 else None,
            "units": obx[6] if len(obx) > 6 else None,
        })
    return {
        "valid": True,
        "message_type": message_type,
        "synthetic_patient_identifier": patient_identifier,
        "observation_count": len(observations),
        "observations": observations,
        "note": "Parsed fields are illustrative and are not a complete HL7-to-FHIR mapping.",
    }

def validate_dhis2_payload(payload: dict[str, Any]) -> dict[str, Any]:
    errors: list[dict[str, str]] = []
    data_set = payload.get("dataSet")
    period = payload.get("period")
    org_unit = payload.get("orgUnit")
    values = payload.get("dataValues")
    for key, value in (("dataSet", data_set), ("period", period), ("orgUnit", org_unit)):
        if not isinstance(value, str) or not value.strip():
            errors.append({"path": key, "code": "REQUIRED_NONEMPTY_STRING"})
    if not isinstance(values, list) or not values:
        errors.append({"path": "dataValues", "code": "REQUIRED_NONEMPTY_ARRAY"})
    else:
        for index, item in enumerate(values):
            if not isinstance(item, dict):
                errors.append({"path": f"dataValues[{index}]", "code": "EXPECTED_OBJECT"})
                continue
            for key in ("dataElement", "value"):
                if key not in item or item[key] in (None, ""):
                    errors.append({"path": f"dataValues[{index}].{key}", "code": "REQUIRED"})
    return _result(errors)

def validate_echis_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Validate a locally defined mock contract, not an official eCHIS schema."""
    errors: list[dict[str, str]] = []
    required = ("eventId", "eventType", "eventDate", "facilityCode", "payloadVersion")
    for key in required:
        if not isinstance(payload.get(key), str) or not payload[key].strip():
            errors.append({"path": key, "code": "REQUIRED_NONEMPTY_STRING"})
    if payload.get("eventType") not in {"household_visit", "referral", "service_aggregate"}:
        errors.append({"path": "eventType", "code": "UNSUPPORTED_MOCK_EVENT_TYPE"})
    return _result(errors)
