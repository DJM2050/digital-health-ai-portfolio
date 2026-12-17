from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from .service import TerminologyService,TerminologyError
class Strict(BaseModel): model_config=ConfigDict(extra="forbid")
class Resolve(Strict):
 source_system:str=Field(min_length=1,max_length=256)
 source_code:str=Field(min_length=1,max_length=256)
 source_display:str|None=None
class AddMapping(Strict):
 source_system:str; source_code:str; source_display:str
 target_system:str; target_code:str; target_display:str
 source_reference:str; approved_by:str
class ReviewMapping(Strict):
 target_system:str; target_code:str; target_display:str
 source_reference:str; reviewer_id:str
def create_app(service=None):
 app=FastAPI(title="Project 19 Health Terminology Mapping & Value-Set Service",version="0.1.0")
 app.state.service=service or TerminologyService()
 def call(fn,*a,**kw):
  try:return fn(*a,**kw)
  except TerminologyError as e: raise HTTPException(status_code=409,detail=str(e)) from e
 @app.get("/health/live")
 def health(): return {"status":"ok","data_mode":"synthetic-only","official_terminology_service":False}
 @app.get("/v1/mappings")
 def mappings(): return app.state.service.list_mappings()
 @app.post("/v1/resolve")
 def resolve(b:Resolve): return call(app.state.service.resolve,**b.model_dump())
 @app.post("/v1/mappings",status_code=201)
 def add(b:AddMapping): return call(app.state.service.add_mapping,**b.model_dump())
 @app.get("/v1/review-queue")
 def queue(status:str="open"): return call(app.state.service.list_review_queue,status)
 @app.post("/v1/review-queue/{queue_id}/map")
 def map_review(queue_id:str,b:ReviewMapping): return call(app.state.service.resolve_review,queue_id,**b.model_dump())
 return app
app=create_app()
