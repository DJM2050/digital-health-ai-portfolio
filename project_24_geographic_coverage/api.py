from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
from .core import analyse_coverage
class CoverageRequest(BaseModel):
 facilities:list[dict]=Field(min_length=1)
 settlements:list[dict]=Field(min_length=1)
 threshold_km:float=Field(default=5,gt=0)
 uncertainty_pct:float=Field(default=15,ge=0,lt=100)
def create_app():
 app=FastAPI(title="Project 24 — Geographic Coverage Analytics")
 @app.get("/health/live")
 def health(): return {"status":"ok","data_mode":"synthetic-only","road_network_routing":False}
 @app.post("/coverage")
 def coverage(req:CoverageRequest):
  try:return analyse_coverage(req.facilities,req.settlements,req.threshold_km,req.uncertainty_pct)
  except (ValueError,KeyError,TypeError) as e: raise HTTPException(422,str(e)) from e
 return app
app=create_app()
