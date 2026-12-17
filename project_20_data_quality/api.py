"""Strict API for the synthetic Project 20 observability service."""
from typing import Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from .service import DataQualityObservatory, ObservatoryError, RULES

class Strict(BaseModel):
    model_config=ConfigDict(extra="forbid")

class AssessmentRequest(Strict):
    batch_id: str=Field(min_length=1,max_length=128)
    rows: list[dict[str,Any]]=Field(min_length=1)
    etl_summary: dict[str,int]
    lineage_events: list[dict[str,str]]=Field(default_factory=list)

class ReviewRequest(Strict):
    reviewer_id: str=Field(min_length=1,max_length=128)
    decision: str
    note: str=Field(min_length=1,max_length=2000)

def create_app(service: DataQualityObservatory | None=None):
    app=FastAPI(title="Project 20 Health Data Quality & Lineage Observatory",version="0.1.0")
    app.state.service=service or DataQualityObservatory()
    def call(fn,*args,**kwargs):
        try: return fn(*args,**kwargs)
        except ObservatoryError as exc: raise HTTPException(status_code=409,detail=str(exc)) from exc
    @app.get("/health/live")
    def health(): return {"status":"ok","data_mode":"synthetic-only","live_dhis2_connection":False,"live_echis_connection":False}
    @app.get("/v1/rules")
    def rules(): return {"rule_set_version":"1.0.0","rules":RULES}
    @app.post("/v1/assess",status_code=201)
    def assess(body:AssessmentRequest): return call(app.state.service.assess,**body.model_dump())
    @app.get("/v1/findings")
    def findings(status:str|None=None): return call(app.state.service.list_findings,status)
    @app.post("/v1/findings/{finding_id}/review")
    def review(finding_id:str,body:ReviewRequest): return call(app.state.service.review_finding,finding_id,**body.model_dump())
    return app

app=create_app()
