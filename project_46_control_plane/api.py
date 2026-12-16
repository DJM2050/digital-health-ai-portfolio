import os, uuid
from fastapi import FastAPI, HTTPException, Header, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field
from .store import OperationsStore
from .engine import service_assessment, make_batch_id

app=FastAPI(title="Project 46 Digital Health Operations Control Plane",version="1.0.0")
store=OperationsStore(os.getenv("PROJECT46_DB_PATH",":memory:"))
class Event(BaseModel):
    model_config=ConfigDict(extra="forbid")
    service:str=Field(min_length=1,max_length=80)
    status_code:int=Field(ge=100,le=599)
    latency_ms:float=Field(ge=0)
    timestamp:str=Field(min_length=1,max_length=64)
    correlation_id:str|None=Field(default=None,max_length=100)
class Batch(BaseModel):
    events:list[Event]=Field(min_length=1,max_length=10000)
class Transition(BaseModel):
    action:str
    actor:str=Field(min_length=1,max_length=100)
    expected_version:int=Field(ge=1)
    note:str|None=Field(default=None,max_length=1000)
    owner:str|None=Field(default=None,max_length=100)
@app.get("/")
def dashboard(): return FileResponse("project_46_control_plane/dashboard.html")
@app.get("/health")
def health(): return {"status":"ok","component":"project-46-control-plane","mode":"synthetic-demo"}
@app.post("/v1/telemetry/batches")
def ingest(batch:Batch,idempotency_key:str|None=Header(default=None,alias="Idempotency-Key")):
    try:
        key=make_batch_id(idempotency_key or str(uuid.uuid4()))
        report=service_assessment([e.model_dump(exclude_none=True) for e in batch.events])
        return store.ingest(key,report)
    except ValueError as exc: raise HTTPException(status_code=422,detail=str(exc)) from exc
@app.get("/v1/incidents")
def incidents(status:str|None=Query(default=None,pattern="^(open|acknowledged|resolved)$")):
    return {"items":store.list_incidents(status),"metrics":store.metrics()}
@app.post("/v1/incidents/{incident_id}/transitions")
def transition(incident_id:str,request:Transition):
    try: return store.transition(incident_id,request.action,request.actor,request.expected_version,request.note,request.owner)
    except KeyError as exc: raise HTTPException(status_code=404,detail=str(exc)) from exc
    except RuntimeError as exc: raise HTTPException(status_code=409,detail=str(exc)) from exc
    except ValueError as exc: raise HTTPException(status_code=422,detail=str(exc)) from exc
@app.get("/v1/incidents/{incident_id}/audit")
def audit(incident_id:str):
    rows=store.audit_for(incident_id)
    if not rows: raise HTTPException(status_code=404,detail="incident not found")
    return {"items":rows}
@app.get("/metrics")
def metrics():
    m=store.metrics()
    return "\n".join([f"project46_incidents_open {m['open']}",f"project46_incidents_acknowledged {m['acknowledged']}",f"project46_incidents_resolved {m['resolved']}",f"project46_telemetry_batches_total {m['telemetry_batches']}","project46_automated_remediation_authorized 0"])
