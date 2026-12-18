import os
from fastapi import FastAPI
from pydantic import BaseModel,ConfigDict
from .contract import CONTRACT_VERSION,SQLiteEventStore,validate_event
from .project17_bridge import validate_against_project17
class Strict(BaseModel):model_config=ConfigDict(extra="forbid")
class Event(Strict):
    event_id:str;contract_version:str;event_type:str;occurred_at:str
    source_system:str;idempotency_key:str;data:dict
def create_app(store=None,database_path:str|None=None):
    app=FastAPI(title="Project 64 — eCHIS Integration Adapter",version="0.1.0")
    app.state.store=store or SQLiteEventStore(database_path or os.getenv("PROJECT64_EVENT_DATABASE",":memory:"))
    @app.get("/health/live")
    def health():return {"status":"ok","data_mode":"synthetic-only","official_echis_contract":False,"event_store":"sqlite"}
    @app.get("/v1/contract")
    def contract():return {"contract_version":CONTRACT_VERSION,"event_types":["household_visit","referral","service_contact","stock_movement"]}
    @app.post("/v1/validate")
    def validate(body:Event):return {"valid":not validate_event(body.model_dump()),"errors":validate_event(body.model_dump())}
    @app.post("/v1/events")
    def ingest(body:Event):return app.state.store.ingest(body.model_dump())
    @app.post("/v1/validate/project17")
    def validate_against_project17_contract(body:Event):
        try:
            return validate_against_project17(body.model_dump())
        except ValueError as exc:
            return {"status":"rejected","project17_validation":{"valid":False,
                "errors":[{"code":"ADAPTER_MAPPING_INVALID","message":str(exc)}]}}
    return app
app=create_app()
