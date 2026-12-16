"""Synthetic interoperability sandbox. No live health-system connections."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Any
from .validators import (
    validate_fhir_resource, parse_hl7v2_message,
    validate_dhis2_payload, validate_echis_payload,
)

from .terminology import map_local_code

app = FastAPI(
    title="Project 37 — Digital Health Interoperability Sandbox",
    version="0.1.0",
    description="Synthetic-data interoperability demonstration; no live health-system integration.",
)

class FHIRRequest(BaseModel):
    resource: dict[str, Any]

class HL7Request(BaseModel):
    message: str = Field(min_length=1, max_length=100_000)

class PayloadRequest(BaseModel):
    payload: dict[str, Any]

@app.get("/health")
def health():
    return {"status": "ok", "mode": "synthetic-only", "live_integrations": False}

@app.post("/v1/fhir/validate")
def fhir_validate(request: FHIRRequest):
    result = validate_fhir_resource(request.resource)
    return {"standard": "FHIR R4", "validation_level": "lightweight-structural", **result}

@app.post("/v1/hl7v2/parse")
def hl7_parse(request: HL7Request):
    try:
        return {"standard": "HL7 v2", "scope": "narrow-synthetic-subset", **parse_hl7v2_message(request.message)}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail={"code": "HL7_MESSAGE_INVALID", "message": str(exc)})

@app.post("/v1/dhis2/validate")
def dhis2_validate(request: PayloadRequest):
    return {"system": "DHIS2", "mode": "payload-shape-only", **validate_dhis2_payload(request.payload)}

@app.post("/v1/echis/validate")
def echis_validate(request: PayloadRequest):
    return {"system": "eCHIS", "mode": "simulated-contract-only", **validate_echis_payload(request.payload)}


class TerminologyRequest(BaseModel):
    local_code: str = Field(min_length=1, max_length=128)

@app.post("/v1/terminology/map")
def terminology_map(request: TerminologyRequest):
    """Exact-match demonstration crosswalk; unknown codes are never guessed."""
    return {"system": "LOINC", **map_local_code(request.local_code)}
