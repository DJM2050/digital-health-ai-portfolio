import os
from typing import Literal
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
from .engine import ReferralCoordinator,ReferralCoordinationError
class ReferralCreate(BaseModel):external_referral_id:str;source_system:str;source_facility:str;destination_facility:str;created_at:str;due_at:str
class Transition(BaseModel):target:str;actor_id:str=Field(min_length=1,max_length=128);actor_role:Literal["hew","facility_worker","supervisor","integration_service"];source_system:str;occurred_at:str;expected_version:int=Field(ge=1)
def create_app(path=None):
 store=ReferralCoordinator(path or os.getenv("PROJECT06_DATABASE_PATH","project06-referrals.sqlite3"));app=FastAPI(title="Project 06 — Referral & Counter-Referral Coordination",version="0.1.0",description="Synthetic cross-facility referral reconciliation.");app.state.store=store
 @app.get("/health/live")
 def health():return {"status":"ok","project":"06","data_mode":"synthetic-only"}
 @app.post("/v1/referrals",status_code=201)
 def create(body:ReferralCreate):
  try:return store.register(**body.model_dump())
  except ReferralCoordinationError as e:raise HTTPException(422,str(e)) from e
 @app.post("/v1/referrals/{referral_id}/transitions")
 def transition(referral_id,body:Transition,event_key:str):
  try:r=store.transition(referral_id,event_key=event_key,**body.model_dump())
  except ReferralCoordinationError as e:raise HTTPException(409 if "stale" in str(e) else 422,str(e)) from e
  if not r:raise HTTPException(404,"referral not found")
  return r
 @app.get("/v1/referrals/{referral_id}/events")
 def events(referral_id):
  if not store.get(referral_id):raise HTTPException(404,"referral not found")
  return {"events":store.events(referral_id),"integrity_verified":store.verify(referral_id)}
 @app.get("/v1/reconciliation")
 def reconciliation():return {"items":store.reconciliation()}
 @app.get("/v1/workqueue/overdue")
 def overdue(as_of:str):
  try:return {"items":store.overdue(as_of)}
  except ReferralCoordinationError as e:raise HTTPException(422,str(e)) from e
 return app
app=create_app()
