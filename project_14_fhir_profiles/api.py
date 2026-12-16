from fastapi import FastAPI
from pydantic import BaseModel,ConfigDict,Field
from typing import Any
from .profiles import list_profiles
from .validator import validate
class Strict(BaseModel): model_config=ConfigDict(extra="forbid")
class ValidationRequest(Strict):
 profile:str=Field(min_length=1,max_length=512)
 version:str|None=None
 resource:dict[str,Any]
def create_app():
 app=FastAPI(title="Project 14 FHIR R4 Profile Validation Lab",version="0.1.0")
 @app.get("/health/live")
 def health(): return {"status":"ok","data_mode":"synthetic-only","fhir_release":"4.0.1","validation_scope":"selected-profile-constraints"}
 @app.get("/v1/profiles")
 def profiles(): return list_profiles()
 @app.post("/v1/validate")
 def validate_resource(body:ValidationRequest): return validate(body.resource,body.profile,body.version)
 return app
app=create_app()
