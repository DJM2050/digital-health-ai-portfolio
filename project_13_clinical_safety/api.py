from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from .engine import HazardRegister,SafetyError
class Strict(BaseModel): model_config=ConfigDict(extra="forbid")
class Create(Strict):
 hazard_id:str; title:str; hazardous_situation:str; harm:str; affected_users:str; system_component:str; author_id:str; linked_requirements:list[str]=[]
class Assess(Strict):
 actor_id:str; severity:int=Field(ge=1,le=5); likelihood:int=Field(ge=1,le=5); rationale:str
class Control(Strict):
 control_id:str; description:str; control_type:str; owner_id:str; actor_id:str
class Verify(Strict):
 reviewer_id:str; outcome:str; evidence_reference:str
class Decision(Strict):
 reviewer_id:str; decision:str; role:str; rationale:str; expiry:str|None=None
class Close(Strict):
 actor_id:str; closure_reference:str
def create_app(register=None):
 app=FastAPI(title="Project 13 Clinical Safety & Hazard Analysis Workbench",version="0.1.0"); app.state.register=register or HazardRegister()
 def call(fn,*a,**kw):
  try:return fn(*a,**kw)
  except SafetyError as e: raise HTTPException(status_code=409,detail=str(e)) from e
 @app.get("/health/live")
 def health(): return {"status":"ok","data_mode":"synthetic-only","clinical_safety_validation":"not_performed"}
 @app.post("/v1/hazards",status_code=201)
 def create(b:Create): return call(app.state.register.create,**b.model_dump())
 @app.get("/v1/hazards")
 def list_hazards(): return [app.state.register.get(k) for k in sorted(app.state.register.hazards)]
 @app.get("/v1/hazards/{hid}")
 def get(hid:str): return call(app.state.register.get,hid)
 @app.post("/v1/hazards/{hid}/assess")
 def assess(hid:str,b:Assess): return call(app.state.register.assess,hid,**b.model_dump())
 @app.post("/v1/hazards/{hid}/controls")
 def control(hid:str,b:Control):
  data=b.model_dump(); actor=data.pop("actor_id"); return call(app.state.register.add_control,hid,actor_id=actor,**data)
 @app.post("/v1/hazards/{hid}/controls/{cid}/verify")
 def verify(hid:str,cid:str,b:Verify): return call(app.state.register.verify_control,hid,cid,**b.model_dump())
 @app.post("/v1/hazards/{hid}/decision")
 def decide(hid:str,b:Decision): return call(app.state.register.decide,hid,**b.model_dump())
 @app.post("/v1/hazards/{hid}/close")
 def close(hid:str,b:Close): return call(app.state.register.close,hid,**b.model_dump())
 @app.get("/v1/hazards/{hid}/audit")
 def audit(hid:str): return call(app.state.register.audit,hid)
 @app.get("/v1/audit/verify")
 def verify_audit(): return {"valid":app.state.register.verify_audit_chain(),"events":len(app.state.register.events)}
 return app
app=create_app()
