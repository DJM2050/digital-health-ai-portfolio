from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from .pipeline import execute_pipeline

app = FastAPI(title="Project 48 Integrated Incident Intelligence Pipeline", version="1.0.0")

class TelemetryEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    service: str = Field(min_length=1, max_length=80)
    status_code: int = Field(ge=100, le=599)
    latency_ms: float = Field(ge=0)
    timestamp: str = Field(min_length=1, max_length=64)
    correlation_id: str | None = Field(default=None, max_length=100)

class PipelineRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    events: list[TelemetryEvent] = Field(min_length=1, max_length=10000)

@app.get("/health")
def health():
    return {"status": "ok", "component": "project-48-integrated-incident-pipeline", "mode": "synthetic-demo"}

@app.post("/v1/pipeline")
async def run_pipeline(request: PipelineRequest, idempotency_key: str = Header(min_length=1, max_length=128, alias="Idempotency-Key")):
    try:
        events = [event.model_dump(exclude_none=True) for event in request.events]
        return await execute_pipeline(events, idempotency_key)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
