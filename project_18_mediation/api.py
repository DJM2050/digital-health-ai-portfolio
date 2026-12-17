from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from typing import Any
from .router import MediationGateway,MediationError
class Strict(BaseModel): model_config=ConfigDict(extra="forbid")
class Route(Strict):
 route_id:str=Field(min_length=1,max_length=128)
 adapter:str=Field(min_length=1,max_length=128)
 message_types:list[str]
 max_attempts:int=Field(default=3,ge=1,le=10)
class Dispatch(Strict):
 route_id:str
 message_type:str
 payload:dict[str,Any]
 source_system:str
 idempotency_key:str
 correlation_id:str|None=None
class Active(Strict): active:bool
def create_app(gateway=None):
 app=FastAPI(title="Project 18 Mediation & Routing Lab",version="0.1.0")
 app.state.gateway=gateway or MediationGateway()
 app.state.gateway.register_adapter("synthetic-echo",lambda envelope:{"accepted":True,"correlation_id":envelope["correlation_id"]})
 def call(fn,*a,**kw):
  try:return fn(*a,**kw)
  except MediationError as e: raise HTTPException(status_code=409,detail=str(e)) from e
 @app.get("/health/live")
 def health(): return {"status":"ok","data_mode":"synthetic-only","external_adapters_connected":False}
 @app.post("/v1/routes",status_code=201)
 def route(b:Route): return call(app.state.gateway.register_route,**b.model_dump())
 @app.get("/v1/routes")
 def routes(): return list(app.state.gateway.routes.values())
 @app.patch("/v1/routes/{route_id}")
 def activate(route_id:str,b:Active): return call(app.state.gateway.set_route_active,route_id,b.active)
 @app.post("/v1/messages",status_code=202)
 def dispatch(b:Dispatch): return call(app.state.gateway.dispatch,**b.model_dump())
 @app.get("/v1/messages/{message_id}")
 def message(message_id:str): return call(app.state.gateway.get_message,message_id)
 @app.post("/v1/messages/{message_id}/retry")
 def retry(message_id:str): return call(app.state.gateway.retry,message_id)
 @app.get("/v1/dead-letters")
 def dead_letters(): return app.state.gateway.list_dead_letters()
 return app
app=create_app()
