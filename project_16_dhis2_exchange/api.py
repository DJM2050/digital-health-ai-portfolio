from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from typing import Any
from .metadata import catalog
from .validator import validate_payload,reconcile
from .service import ExchangeService
class Strict(BaseModel): model_config=ConfigDict(extra="forbid")
class Payload(Strict):
 payload:dict[str,Any]
 actor_id:str=Field(min_length=1,max_length=128)
class Reconcile(Strict):
 payload:dict[str,Any]
 expected:dict[str,int]
def create_app(service=None):
 app=FastAPI(title="Project 16 DHIS2 Metadata & Aggregate Exchange Sandbox",version="0.1.0"); app.state.service=service or ExchangeService()
 @app.get("/health/live")
 def health(): return {"status":"ok","data_mode":"synthetic-only","live_dhis2_connection":False}
 @app.get("/v1/metadata")
 def metadata(): return catalog()
 @app.post("/v1/validate")
 def validate(b:Payload): return validate_payload(b.payload)
 @app.post("/v1/import",status_code=201)
 def import_payload(b:Payload): return app.state.service.import_payload(b.payload,b.actor_id)
 @app.get("/v1/import/{import_id}")
 def get(import_id:str):
  try:return app.state.service.get(import_id)
  except ValueError as e: raise HTTPException(status_code=404,detail=str(e))
 @app.get("/v1/export/{import_id}")
 def export(import_id:str):
  try:return app.state.service.export_payload(import_id)
  except ValueError as e: raise HTTPException(status_code=409,detail=str(e))
 @app.post("/v1/reconcile")
 def reconcile_payload(b:Reconcile): return reconcile(b.payload,b.expected)
 return app
app=create_app()
