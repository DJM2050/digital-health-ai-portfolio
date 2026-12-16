from fastapi import FastAPI
from pydantic import BaseModel,ConfigDict,Field
from typing import Any
from .contracts import list_contracts,compatibility
from .validator import validate_event
from .service import ContractService
class Strict(BaseModel): model_config=ConfigDict(extra="forbid")
class Validate(Strict):
 version:str=Field(min_length=1,max_length=32)
 payload:dict[str,Any]
class Ingest(Validate):
 actor_id:str=Field(min_length=1,max_length=128)
def create_app(service=None):
 app=FastAPI(title="Project 17 eCHIS Mock Contract & Conformance Simulator",version="0.1.0")
 app.state.service=service or ContractService()
 @app.get("/health/live")
 def health(): return {"status":"ok","data_mode":"synthetic-only","official_echis_schema":False}
 @app.get("/v1/contracts")
 def contracts(): return list_contracts()
 @app.get("/v1/compatibility")
 def compare(from_version:str,to_version:str): return compatibility(from_version,to_version)
 @app.post("/v1/validate")
 def validate(b:Validate): return validate_event(b.payload,b.version)
 @app.post("/v1/events",status_code=201)
 def ingest(b:Ingest): return app.state.service.ingest(b.payload,b.version,b.actor_id)
 @app.get("/v1/errors")
 def errors(): return app.state.service.list_errors()
 return app
app=create_app()
