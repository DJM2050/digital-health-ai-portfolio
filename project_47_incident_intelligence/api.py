from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from .engine import analyze

app = FastAPI(title="Project 47 Evidence-Grounded Incident Intelligence", version="1.0.0")

class Incident(BaseModel):
    model_config = ConfigDict(extra="forbid")
    incident_id: str = Field(min_length=1, max_length=120)
    service: str = Field(min_length=1, max_length=120)
    severity: str
    signals: list[str] = Field(min_length=1, max_length=10)
    status: str

class AnalysisRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    incidents: list[Incident] = Field(max_length=500)

@app.get("/health")
def health():
    return {"status": "ok", "component": "project-47-incident-intelligence", "mode": "synthetic-demo"}

@app.post("/v1/analyze")
def run_analysis(request: AnalysisRequest):
    try:
        return analyze([item.model_dump() for item in request.incidents])
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
