"""FastAPI interface for Project 23."""
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
from .analytics import IndicatorError,calculate_scorecard,DEFINITIONS
class ScorecardRequest(BaseModel):
 records:list[dict]=Field(min_length=1)
 definition_id:str
 period_start:str
 period_end:str
 suppression_threshold:int=Field(default=5,ge=1)
def create_app():
 app=FastAPI(title="Project 23 — Indicator & Cohort Analytics",version="1.0.0")
 @app.get("/health/live")
 def health(): return {"status":"ok","project":"23","data_mode":"synthetic-only","official_indicator_registry":False}
 @app.get("/definitions")
 def definitions(): return {"definitions":DEFINITIONS,"scope":"synthetic demonstration only"}
 @app.post("/scorecards")
 def scorecards(req:ScorecardRequest):
  try: return calculate_scorecard(req.records,req.definition_id,req.period_start,req.period_end,suppression_threshold=req.suppression_threshold)
  except IndicatorError as e: raise HTTPException(status_code=422,detail=str(e)) from e
 return app
app=create_app()
