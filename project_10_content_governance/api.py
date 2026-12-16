from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from .engine import ContentRegistry,ContentError
class Strict(BaseModel): model_config=ConfigDict(extra="forbid")
class Create(Strict):
 content_id:str; title:str; source_language:str; source_text:str; source_reference:str; author_id:str
class Actor(Strict): actor_id:str
class SourceReview(Strict):
 reviewer_id:str; decision:str; reviewer_role:str
class Translation(Strict):
 language:str; text:str; translator_id:str; glossary_version:int|None=None
class TranslationReview(Strict):
 reviewer_id:str; decision:str; reviewer_role:str; notes:str=""
class Publish(Strict): actor_id:str; languages:list[str]
class Glossary(Strict):
 term:str; language:str; preferred_translation:str; source_reference:str; owner_id:str
def create_app(registry=None):
 app=FastAPI(title="Project 10 Multilingual Health Content Governance Studio",version="0.1.0"); app.state.registry=registry or ContentRegistry()
 def call(fn,*a,**kw):
  try:return fn(*a,**kw)
  except ContentError as e: raise HTTPException(status_code=409,detail=str(e)) from e
 @app.get("/health/live")
 def health(): return {"status":"ok","data_mode":"synthetic-only"}
 @app.post("/v1/content",status_code=201)
 def create(b:Create): return call(app.state.registry.create,**b.model_dump())
 @app.get("/v1/content/{cid}")
 def get(cid:str): return call(app.state.registry.get,cid)
 @app.post("/v1/content/{cid}/source/submit")
 def submit(cid:str,b:Actor): return call(app.state.registry.submit_source,cid,b.actor_id)
 @app.post("/v1/content/{cid}/source/review")
 def review(cid:str,b:SourceReview): return call(app.state.registry.review_source,cid,**b.model_dump())
 @app.post("/v1/content/{cid}/translations",status_code=201)
 def add(cid:str,b:Translation): return call(app.state.registry.add_translation,cid,**b.model_dump())
 @app.post("/v1/content/{cid}/translations/{lang}/submit")
 def submit_translation(cid:str,lang:str,b:Actor): return call(app.state.registry.submit_translation,cid,lang,b.actor_id)
 @app.post("/v1/content/{cid}/translations/{lang}/review")
 def review_translation(cid:str,lang:str,b:TranslationReview): return call(app.state.registry.review_translation,cid,lang,**b.model_dump())
 @app.post("/v1/content/{cid}/publish")
 def publish(cid:str,b:Publish): return call(app.state.registry.publish,cid,**b.model_dump())
 @app.post("/v1/glossary",status_code=201)
 def glossary(b:Glossary): return call(app.state.registry.add_glossary_term,**b.model_dump())
 @app.get("/v1/content/{cid}/audit")
 def audit(cid:str): return call(app.state.registry.audit_for,cid)
 return app
app=create_app()
