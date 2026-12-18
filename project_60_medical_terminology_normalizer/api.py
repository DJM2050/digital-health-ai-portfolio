from fastapi import FastAPI
from pydantic import BaseModel,ConfigDict,Field
from .normalizer import TerminologyNormalizer
class Strict(BaseModel):model_config=ConfigDict(extra="forbid")
class Resolve(Strict):surface:str=Field(min_length=1,max_length=512)
class AddAlias(Strict):
    alias:str;concept_id:str;display:str;reviewer_id:str;source_reference:str;mapping_version:str
    approved:bool=False
def create_app(normalizer=None):
    app=FastAPI(title="Project 60 — Medical Terminology Normalizer",version="0.1.0")
    app.state.normalizer=normalizer or TerminologyNormalizer()
    @app.get("/health/live")
    def health():return {"status":"ok","data_mode":"synthetic-only","official_terminology":False}
    @app.post("/v1/resolve")
    def resolve(body:Resolve):return app.state.normalizer.resolve(body.surface)
    @app.post("/v1/aliases",status_code=201)
    def add(body:AddAlias):return app.state.normalizer.add_reviewed_alias(**body.model_dump())
    return app
app=create_app()
