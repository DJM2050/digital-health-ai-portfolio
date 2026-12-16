from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from .engine import DeviceTrustService, TrustError
class Enroll(BaseModel):
    model_config=ConfigDict(extra="forbid")
    device_id:str=Field(min_length=1,max_length=128)
    actor_id:str=Field(min_length=1,max_length=128)
    platform:str
    key_thumbprint:str
    app_version:str=Field(min_length=1,max_length=128)
class SessionRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    device_id:str
    actor_id:str
    key_thumbprint:str
class RefreshRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    session_id:str
    refresh_token:str
    device_id:str
    key_thumbprint:str
class LostRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    actor_id:str
    reason_code:str
def create_app(service=None):
    app=FastAPI(title="Project 09 Device Trust & Secure Session Lifecycle",version="0.1.0")
    app.state.service=service or DeviceTrustService()
    def invoke(fn,*args,**kwargs):
        try:return fn(*args,**kwargs)
        except TrustError as exc: raise HTTPException(status_code=409,detail=str(exc)) from exc
    @app.get("/health/live")
    def live(): return {"status":"ok","data_mode":"synthetic-only","attestation":"external-verifier-required"}
    @app.post("/v1/devices",status_code=201)
    def enroll(body:Enroll): return invoke(app.state.service.enroll,**body.model_dump())
    @app.get("/v1/devices/{device_id}")
    def device(device_id:str): return invoke(app.state.service.public_device,device_id)
    @app.post("/v1/sessions",status_code=201)
    def session(body:SessionRequest): return invoke(app.state.service.issue_session,**body.model_dump())
    @app.post("/v1/sessions/refresh")
    def refresh(body:RefreshRequest): return invoke(app.state.service.refresh,**body.model_dump())
    @app.post("/v1/sessions/{session_id}/logout")
    def logout(session_id:str): return invoke(app.state.service.logout,session_id)
    @app.post("/v1/devices/{device_id}/lost")
    def lost(device_id:str,body:LostRequest): return invoke(app.state.service.mark_lost,device_id,**body.model_dump())
    @app.get("/v1/sessions/{session_id}")
    def session_status(session_id:str): return invoke(app.state.service.public_session,session_id)
    return app
app=create_app()
