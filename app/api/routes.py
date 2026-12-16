from fastapi import APIRouter, Depends, HTTPException
from app.api.auth import require_api_key
from app.schemas.assistant import AskRequest, AskResponse
from app.rag.answer import AssistantService
from app.rag.qdrant_retriever import get_retriever
from app.services.fhir import FHIRService
from app.adapters.dhis2 import DHIS2Adapter
from app.adapters.echis import ECHISAdapter

router = APIRouter(prefix="/v1")
assistant = AssistantService()
fhir = FHIRService()

@router.get("/health")
def health():
    return {"status":"ok","service":"project-35"}

@router.get("/ready")
def ready():
    retrieval = get_retriever().status()
    return {"status":"ready","retrieval":retrieval["backend"],"retrieval_status":retrieval}

@router.post("/assistant/ask", response_model=AskResponse, dependencies=[Depends(require_api_key)])
def ask(payload: AskRequest):
    return assistant.ask(payload.question, payload.top_k)

@router.get("/fhir/Patient/{resource_id}", dependencies=[Depends(require_api_key)])
def patient(resource_id: str):
    result = fhir.get_patient(resource_id)
    if result is None:
        raise HTTPException(status_code=404, detail="FHIR Patient not found")
    return result

@router.get("/fhir/Observation/{resource_id}", dependencies=[Depends(require_api_key)])
def observation(resource_id: str):
    result = fhir.get_observation(resource_id)
    if result is None:
        raise HTTPException(status_code=404, detail="FHIR Observation not found")
    return result

@router.get("/adapters/dhis2/status", dependencies=[Depends(require_api_key)])
def dhis2_status():
    return DHIS2Adapter().status()

@router.get("/adapters/echis/status", dependencies=[Depends(require_api_key)])
def echis_status():
    return ECHISAdapter().status()
