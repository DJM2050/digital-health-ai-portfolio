from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from .engine import assess, synthetic_events

app=FastAPI(title="Project 45 Operations Observability",version="1.0.0",description="Synthetic operational telemetry assessment; no patient data.")
class Event(BaseModel):
    model_config = ConfigDict(extra='forbid')
    service: str=Field(min_length=1,max_length=80)
    status_code: int=Field(ge=100,le=599)
    latency_ms: float=Field(ge=0)
    timestamp: str=Field(min_length=1,max_length=64)
    correlation_id: str|None=Field(default=None,max_length=100)
class AssessmentRequest(BaseModel):
    events: list[Event]=Field(min_length=1,max_length=10000)
@app.get("/health")
def health(): return {"status":"ok","evidence_type":"synthetic_operational_telemetry"}
@app.get("/v1/demo/assessment")
def demo_assessment(): return assess(synthetic_events())
@app.post("/v1/assessment")
def create_assessment(request: AssessmentRequest):
    try: return assess([event.model_dump(exclude_none=True) for event in request.events])
    except ValueError as exc: raise HTTPException(status_code=422,detail=str(exc)) from exc
