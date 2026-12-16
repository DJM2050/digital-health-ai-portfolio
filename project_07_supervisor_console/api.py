from fastapi import FastAPI,HTTPException,Query
from pydantic import BaseModel,ConfigDict,Field
from .engine import SnapshotError,build_console,validate_snapshot
class Snapshot(BaseModel):
 model_config=ConfigDict(extra="forbid")
 snapshot_id:str=Field(min_length=1,max_length=128)
 generated_at:str
 tasks:list[dict]=Field(default_factory=list)
 referrals:list[dict]=Field(default_factory=list)
 devices:list[dict]=Field(default_factory=list)
 exceptions:list[dict]=Field(default_factory=list)
def create_app():
 app=FastAPI(title="Project 07 Supervisor Field Operations Console",version="0.1.0"); app.state.snapshot=None
 @app.get("/health/live")
 def live(): return {"status":"ok","data_mode":"synthetic-only"}
 @app.post("/v1/snapshots",status_code=202)
 def ingest(snapshot:Snapshot):
  data=snapshot.model_dump()
  try: validate_snapshot(data)
  except SnapshotError as e: raise HTTPException(status_code=422,detail=str(e)) from e
  app.state.snapshot=data
  return {"accepted":True,"snapshot_id":data["snapshot_id"],"data_mode":"synthetic-only"}
 @app.get("/v1/console")
 def console(as_of:str|None=None,region:str|None=Query(default=None,max_length=128),facility:str|None=Query(default=None,max_length=128)):
  if app.state.snapshot is None: raise HTTPException(status_code=409,detail="no operational snapshot submitted")
  try: return build_console(app.state.snapshot,as_of=as_of,region=region,facility=facility)
  except SnapshotError as e: raise HTTPException(status_code=422,detail=str(e)) from e
 return app
app=create_app()
