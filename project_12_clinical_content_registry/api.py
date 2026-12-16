from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from .engine import ClinicalContentRegistry,ReleaseError
class Strict(BaseModel): model_config=ConfigDict(extra="forbid")
class Create(Strict):
 release_id:str; content_id:str; content_version:int=Field(ge=1); language:str; title:str; body:str; source_reference:str; author_id:str; effective_from:str; effective_until:str|None=None
class Actor(Strict): actor_id:str
class Review(Strict):
 reviewer_id:str; decision:str; role:str; approval_reference:str
class Rollback(Strict):
 actor_id:str; reason:str
def create_app(registry=None):
 app=FastAPI(title="Project 12 Clinical Content Release Registry",version="0.1.0"); app.state.registry=registry or ClinicalContentRegistry()
 def call(fn,*a,**kw):
  try:return fn(*a,**kw)
  except ReleaseError as e: raise HTTPException(status_code=409,detail=str(e)) from e
 @app.get("/health/live")
 def health(): return {"status":"ok","data_mode":"synthetic-only","clinical_validation":"not_performed"}
 @app.post("/v1/releases",status_code=201)
 def create(b:Create): return call(app.state.registry.create,**b.model_dump())
 @app.get("/v1/releases/{rid}")
 def get(rid:str): return call(app.state.registry.get,rid)
 @app.post("/v1/releases/{rid}/submit")
 def submit(rid:str,b:Actor): return call(app.state.registry.submit,rid,b.actor_id)
 @app.post("/v1/releases/{rid}/review")
 def review(rid:str,b:Review): return call(app.state.registry.review,rid,**b.model_dump())
 @app.post("/v1/releases/{rid}/activate")
 def activate(rid:str,b:Actor): return call(app.state.registry.activate,rid,b.actor_id)
 @app.post("/v1/releases/{rid}/retire")
 def retire(rid:str,b:Rollback): return call(app.state.registry.retire,rid,b.actor_id,b.reason)
 @app.get("/v1/content/{content_id}/{language}/current")
 def current(content_id:str,language:str,at:str|None=None): return call(app.state.registry.get_current,content_id,language,at)
 @app.post("/v1/content/{content_id}/{language}/rollback/{target_release_id}")
 def rollback(content_id:str,language:str,target_release_id:str,b:Rollback): return call(app.state.registry.rollback,content_id,language,target_release_id,b.actor_id,b.reason)
 @app.get("/v1/releases/{rid}/audit")
 def audit(rid:str): return call(app.state.registry.audit,rid)
 return app
app=create_app()
