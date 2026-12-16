import os
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
from .engine import ImmunizationOps,ImmunizationOpsError
class Profile(BaseModel):profile_code:str;version:int=Field(ge=1);source_reference:str;approved_by:str;effective_from:str;event_codes:list[str]
class Session(BaseModel):profile_id:str;facility_code:str;session_date:str;capacity:int=Field(ge=1)
class Booking(BaseModel):synthetic_subject_id:str;event_code:str;due_date:str
class Attendance(BaseModel):status:str

def create_app(database_path=None):
 store=ImmunizationOps(database_path or os.getenv("PROJECT05_DATABASE_PATH","project05-immunization.sqlite3"));app=FastAPI(title="Project 05 — Immunization Session Operations",version="0.1.0",description="Schedule-profile-driven session operations; no built-in clinical schedule.");app.state.store=store
 @app.get("/health/live")
 def health():return {"status":"ok","project":"05","data_mode":"synthetic-only"}
 @app.post("/v1/profiles",status_code=201)
 def profile(body:Profile):
  try:return store.register_profile(**body.model_dump())
  except ImmunizationOpsError as e:raise HTTPException(422,str(e)) from e
 @app.post("/v1/sessions",status_code=201)
 def session(body:Session):
  try:return store.create_session(**body.model_dump())
  except ImmunizationOpsError as e:raise HTTPException(422,str(e)) from e
 @app.post("/v1/sessions/{session_id}/appointments",status_code=201)
 def book(session_id,body:Booking):
  try:return store.book(session_id=session_id,**body.model_dump())
  except ImmunizationOpsError as e:raise HTTPException(422,str(e)) from e
 @app.post("/v1/appointments/{appointment_id}/attendance")
 def attendance(appointment_id,body:Attendance):
  try:r=store.attendance(appointment_id,body.status)
  except ImmunizationOpsError as e:raise HTTPException(422,str(e)) from e
  if not r:raise HTTPException(404,"appointment not found")
  return r
 @app.get("/v1/workqueue/missed")
 def missed(as_of:str):
  try:return {"items":store.missed_workqueue(as_of)}
  except ImmunizationOpsError as e:raise HTTPException(422,str(e)) from e
 @app.get("/v1/indicators")
 def indicators():return store.indicators()
 return app
app=create_app()
