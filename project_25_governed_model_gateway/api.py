from fastapi import FastAPI,HTTPException,Header
from pydantic import BaseModel,Field
from .gateway import GovernedGateway,GatewayError
class Request(BaseModel):
 prompt:str=Field(min_length=1,max_length=8000)
 task:str
 actor_id:str
 role:str
def create_app(token="ci-project25-token",limit=30):
 app=FastAPI(title="Project 25 — Governed AI Model Gateway"); gateway=GovernedGateway(token,requests_per_minute=limit);app.state.gateway=gateway
 @app.get("/health/live")
 def health():return {"status":"ok","external_providers_enabled":False,"default_route":"local_deterministic_mock"}
 @app.post("/v1/generate")
 def generate(req:Request,authorization:str|None=Header(default=None)):
  try:return gateway.route(req.prompt,req.task,{"actor_id":req.actor_id,"role":req.role,"request_bucket":req.actor_id},authorization.removeprefix("Bearer ") if authorization else None)
  except PermissionError as e:raise HTTPException(401,str(e)) from e
  except GatewayError as e:raise HTTPException(422,str(e)) from e
  except RuntimeError as e:raise HTTPException(429,str(e)) from e
 return app
app=create_app()
