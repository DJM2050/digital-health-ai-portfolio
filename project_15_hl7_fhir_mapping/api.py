from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from .service import ReconciliationService,ReconciliationError
class Strict(BaseModel): model_config=ConfigDict(extra="forbid")
class Process(Strict):
 message:str=Field(min_length=1,max_length=100000)
 actor_id:str=Field(min_length=1,max_length=128)
class Resolve(Strict):
 actor_id:str=Field(min_length=1,max_length=128)
 resolution_note:str=Field(min_length=1,max_length=1000)
def create_app(service=None):
 app=FastAPI(title="Project 15 HL7 v2 to FHIR R4 Mapping & Reconciliation Lab",version="0.1.0")
 app.state.service=service or ReconciliationService()
 def call(fn,*a,**kw):
  try:return fn(*a,**kw)
  except ReconciliationError as e: raise HTTPException(status_code=409,detail=str(e)) from e
 @app.get("/health/live")
 def health(): return {"status":"ok","data_mode":"synthetic-only","mapping_version":"1.0.0","live_integrations":False}
 @app.post("/v1/reconciliations",status_code=201)
 def process(b:Process): return call(app.state.service.process,b.message,b.actor_id)
 @app.get("/v1/reconciliations/{rid}")
 def get(rid:str): return call(app.state.service.get,rid)
 @app.get("/v1/errors")
 def errors(status:str|None=None): return app.state.service.list_errors(status)
 @app.post("/v1/errors/{eid}/resolve")
 def resolve(eid:str,b:Resolve): return call(app.state.service.resolve_error,eid,b.actor_id,b.resolution_note)
 return app
app=create_app()
