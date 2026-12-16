from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from .engine import build_scorecard

app = FastAPI(title="Project 49 Programme Performance and Regional Variation Analytics", version="1.0.0")

class Observation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    month: str = Field(min_length=7, max_length=7)
    region: str = Field(min_length=1, max_length=80)
    facility_id: str = Field(min_length=1, max_length=80)
    indicator: str = Field(min_length=1, max_length=100)
    reported_value: str
    target_value: str
    completeness_pct: str
    reporting_delay_days: str

class ScorecardRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    observations: list[Observation] = Field(max_length=100000)

@app.get("/health")
def health():
    return {"status": "ok", "component": "project-49-programme-performance", "mode": "synthetic-demo"}

@app.post("/v1/scorecard")
def scorecard(request: ScorecardRequest):
    try:
        return build_scorecard([x.model_dump() for x in request.observations])
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
