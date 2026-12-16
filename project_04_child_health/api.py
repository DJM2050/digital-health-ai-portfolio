import os
from typing import Literal
from fastapi import FastAPI,Header,HTTPException
from pydantic import BaseModel,Field
from .engine import ChildHealthWorkflow,ChildWorkflowError

class CaseCreate(BaseModel):
 synthetic_subject_id:str=Field(min_length=7,max_length=64)
 facility_code:str=Field(min_length=2,max_length=32)
class EventCreate(BaseModel):
 event_type:str; actor_id:str=Field(min_length=1,max_length=128); actor_role:Literal["hew","facility_worker","supervisor","system"]; occurred_at:str; reference_code:str|None=None
class Transition(BaseModel):
 target:Literal["escalation_requested","handed_off","follow_up_due","closed"]; actor_id:str=Field(min_length=1,max_length=128); actor_role:Literal["hew","facility_worker","supervisor","system"]; expected_version:int=Field(ge=1); occurred_at:str; reference_code:str|None=None

def create_app(database_path=None):
 store=ChildHealthWorkflow(database_path or os.getenv("PROJECT04_DATABASE_PATH","project04-child-health.sqlite3")); app=FastAPI(title="Project 04 — Child Health Workflow",version="0.1.0",description="Synthetic workflow coordination only; no automated clinical classification."); app.state.store=store
 @app.get("/health/live")
 def health():return {"status":"ok","project":"04","data_mode":"synthetic-only"}
 @app.post("/v1/cases",status_code=201)
 def create(body:CaseCreate):
  try:return store.create_case(**body.model_dump())
  except ChildWorkflowError as exc:raise HTTPException(422,str(exc)) from exc
 @app.get("/v1/cases/{case_id}")
 def get(case_id):
  row=store.get_case(case_id)
  if not row:raise HTTPException(404,"case not found")
  return row
 @app.post("/v1/cases/{case_id}/events",status_code=201)
 def event(case_id,body:EventCreate,idempotency_key:str=Header(alias="Idempotency-Key",min_length=8,max_length=128)):
  try:return store.record_event(case_id=case_id,event_key=idempotency_key,**body.model_dump())
  except ChildWorkflowError as exc:raise HTTPException(422,str(exc)) from exc
 @app.post("/v1/cases/{case_id}/transitions")
 def transition(case_id,body:Transition,idempotency_key:str=Header(alias="Idempotency-Key",min_length=8,max_length=128)):
  try:result=store.transition(case_id=case_id,event_key=idempotency_key,**body.model_dump())
  except ChildWorkflowError as exc:raise HTTPException(409 if "stale" in str(exc) else 422,str(exc)) from exc
  if result is None:raise HTTPException(404,"case not found")
  return result
 @app.get("/v1/cases/{case_id}/timeline")
 def timeline(case_id):
  if not store.get_case(case_id):raise HTTPException(404,"case not found")
  return {"events":store.timeline(case_id),"integrity_verified":store.verify(case_id)}
 return app
app=create_app()
