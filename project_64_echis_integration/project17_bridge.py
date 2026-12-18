"""Adapter from the portfolio-owned Project 64 envelope to Project 17 mock v2."""
from __future__ import annotations
from datetime import datetime
from project_17_echis_contracts.validator import validate_event as validate_project17_event
from .contract import validate_event as validate_project64_event

def adapt_to_project17(payload:dict,target_version:str="2.0.0")->dict:
    errors=validate_project64_event(payload)
    if errors:
        raise ValueError("Project 64 event is invalid: "+"; ".join(errors))
    data=payload["data"]
    facility=data.get("facility_code")
    if not isinstance(facility,str) or not facility.strip():
        raise ValueError("data.facility_code is required for the Project 17 exchange contract")
    occurred=datetime.fromisoformat(payload["occurred_at"].replace("Z","+00:00"))
    return {
        "eventId":payload["event_id"],
        "eventType":payload["event_type"],
        "eventDate":occurred.date().isoformat(),
        "facilityCode":facility,
        "payloadVersion":target_version,
        "sourceSystem":payload["source_system"],
        "clientCorrelationId":payload["idempotency_key"],
        "data":data,
    }

def validate_against_project17(payload:dict,target_version:str="2.0.0")->dict:
    adapted=adapt_to_project17(payload,target_version)
    result=validate_project17_event(adapted,target_version)
    return {"adapted_payload":adapted,"project17_validation":result,
            "status":"valid" if result["valid"] else "rejected"}
