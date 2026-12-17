from fastapi import FastAPI,HTTPException
from pydantic import BaseModel
from .training import MODULES,lms_event
class EventRequest(BaseModel):
 platform:str
 learner_id:str
 module_id:str
 status:str
 occurred_at:str
def create_app():
 app=FastAPI(title="Project 34 — Training and ToT")
 @app.get("/health/live")
 def health():return {"status":"ok","live_lms_connection":False,"curriculum_modules":len(MODULES)}
 @app.get("/curriculum")
 def curriculum():return {"modules":MODULES,"delivery_mode":"illustrative ToT curriculum"}
 @app.post("/lms/events")
 def event(req:EventRequest):
  try:return lms_event(req.platform,req.learner_id,req.module_id,req.status,req.occurred_at)
  except ValueError as e:raise HTTPException(422,str(e)) from e
 return app
app=create_app()
