"""Fail-closed FastAPI orchestration with auth, source gates and SQLite metadata audit."""
from __future__ import annotations
import hashlib
import json
import os
import sqlite3
import uuid
from pathlib import Path
from typing import Any,Callable

from fastapi import FastAPI,HTTPException,Depends,Header,Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel,ConfigDict,Field

from project_62_safety_guardrails_clinical_qa.guardrails import (
    assess_request,assess_response,assess_retrieved_evidence)
from project_44_multilingual_assistant.core import retrieve as retrieve_project44
from project_58_model_deploy_ops.providers import LocalOpenAICompatibleProvider

class Strict(BaseModel):
    model_config=ConfigDict(extra="forbid")

class AssistRequest(Strict):
    request_id:str=Field(min_length=8,max_length=128)
    question:str=Field(min_length=3,max_length=4000)
    language:str=Field(pattern="^(en|am|om|ti)$")

class Project44Retriever:
    """Reuse the portfolio's explicit-language offline source pack."""
    def retrieve(self,question:str,language:str)->list[dict]:
        if language not in {"en","am","om"}:
            return []
        try:
            result=retrieve_project44(question,language)
        except ValueError:
            return []
        if result.get("status")!="answered" or not result.get("source_id"):
            return []
        return [{"source_id":result["source_id"],"title":result.get("title","Reference"),
          "text":result.get("answer",""),"score":result.get("score"),
          "review_status":result.get("review_status"),"route":result.get("route"),
          "source":result.get("source")}]

class ExtractiveResponseModel:
    """Safe offline default: return retrieved text verbatim, without LLM generation."""
    mode="extractive_reference"
    def generate(self,question:str,documents:list[dict],language:str)->dict:
        text="\\n\\n".join(
            f"{document.get('title','Reference')}: {document['text']}"
            for document in documents)
        return {"text":text,"citation_ids":[document["source_id"] for document in documents]}

def _build_response_model():
    base_url=os.getenv("HEP_ASSIST_MODEL_BASE_URL")
    model_name=os.getenv("HEP_ASSIST_MODEL_NAME")
    if bool(base_url)!=bool(model_name):
        raise ValueError("HEP_ASSIST_MODEL_BASE_URL and HEP_ASSIST_MODEL_NAME must be configured together")
    if base_url and model_name:
        return LocalOpenAICompatibleProvider(base_url,model_name,api_key=os.getenv("HEP_ASSIST_MODEL_API_KEY"))
    return ExtractiveResponseModel()

def _tokens_from_environment()->dict[str,str]:
    raw=os.getenv("HEP_ASSIST_TOKENS","")
    if not raw:return {}
    try:parsed=json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=503,detail="HEP Assist demo token configuration is invalid") from exc
    if not isinstance(parsed,dict) or any(not isinstance(k,str) or not isinstance(v,str) for k,v in parsed.items()):
        raise HTTPException(status_code=503,detail="HEP Assist demo token configuration must map tokens to roles")
    return parsed

def create_app(retriever=None,response_model=None,token_roles_config:dict[str,str]|None=None,
               audit_database_path:str|None=None):
    app=FastAPI(title="Project 59 — HEP Assist-Style API Orchestration",version="0.2.0")
    app.state.retriever=retriever or Project44Retriever()
    app.state.response_model=response_model or _build_response_model()
    app.state.token_roles_config=dict(token_roles_config) if token_roles_config is not None else None
    db_path=audit_database_path if audit_database_path is not None else os.getenv("HEP_ASSIST_AUDIT_DATABASE_PATH",":memory:")
    if db_path!=":memory:":Path(db_path).parent.mkdir(parents=True,exist_ok=True)
    audit_db=sqlite3.connect(db_path,timeout=10,check_same_thread=False)
    audit_db.execute("""CREATE TABLE IF NOT EXISTS assist_audit(
        id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL,
        request_id_sha256 TEXT NOT NULL, actor_role TEXT NOT NULL,
        outcome TEXT NOT NULL, source_count INTEGER NOT NULL)""")
    audit_db.commit()
    app.state.audit_db=audit_db
    app.state.idempotency={}

    def current_tokens()->dict[str,str]:
        return dict(app.state.token_roles_config) if app.state.token_roles_config is not None else _tokens_from_environment()

    def require_roles(*allowed_roles:str)->Callable:
        def dependency(authorization:str|None=Header(default=None))->dict:
            if not authorization or not authorization.startswith("Bearer "):
                raise HTTPException(status_code=401,detail="Bearer token required")
            token=authorization[7:].strip()
            role=current_tokens().get(token)
            if role is None:
                raise HTTPException(status_code=401,detail="Invalid bearer token")
            if role not in allowed_roles:
                raise HTTPException(status_code=403,detail="Role is not authorized for this operation")
            return {"role":role}
        return dependency

    def record_audit(request_id:str,actor_role:str,outcome:str,source_count:int)->None:
        digest=hashlib.sha256(request_id.encode("utf-8")).hexdigest()
        app.state.audit_db.execute(
            "INSERT INTO assist_audit(timestamp,request_id_sha256,actor_role,outcome,source_count) VALUES(datetime('now'),?,?,?,?)",
            (digest,actor_role,outcome,source_count))
        app.state.audit_db.commit()

    @app.middleware("http")
    async def response_headers(request:Request,call_next):
        request_id=request.headers.get("X-Request-ID") or str(uuid.uuid4())
        try:
            response=await call_next(request)
        except Exception:
            raise
        response.headers["X-Request-ID"]=request_id
        response.headers["X-Content-Type-Options"]="nosniff"
        response.headers["Cache-Control"]="no-store"
        return response

    @app.get("/health/live")
    def health():
        return {"status":"ok","service":"project-59","data_mode":"synthetic-only",
                "model_provider_configured":isinstance(app.state.response_model,LocalOpenAICompatibleProvider),"oidc_connected":False}

    @app.get("/health/ready")
    def readiness():
        configured=bool(current_tokens())
        return JSONResponse(status_code=200 if configured else 503,
            content={"ready":configured,"demo_bearer_auth_configured":configured,
                     "model_provider_configured":isinstance(app.state.response_model,LocalOpenAICompatibleProvider),"durable_audit":db_path!=":memory:"})

    @app.post("/v1/assist")
    def assist(request:AssistRequest,actor:dict=Depends(require_roles("frontline_worker","supervisor","platform_admin"))):
        fingerprint=hashlib.sha256(json.dumps(
            {"question":request.question,"language":request.language},
            sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")).hexdigest()
        prior=app.state.idempotency.get(request.request_id)
        if prior:
            if prior["fingerprint"]!=fingerprint:
                raise HTTPException(status_code=409,detail="request_id reused with different question or language")
            return prior["response"]

        preflight=assess_request(request.question,evidence_ids=None,approved_protocol=False)
        if preflight["action"] in {"block","human_review_required"} and preflight["reason"]!="no_approved_source_evidence":
            response={"status":"escalation_required","action":preflight["action"],
                      "reason":preflight["reason"],"citations":[]}
            record_audit(request.request_id,actor["role"],response["status"],0)
            app.state.idempotency[request.request_id]={"fingerprint":fingerprint,"response":response}
            return response

        documents=app.state.retriever.retrieve(request.question,request.language)
        evidence_policy=assess_retrieved_evidence(documents)
        if evidence_policy["action"]!="allow_limited":
            response={"status":"abstained","reason":evidence_policy["reason"],"citations":[]}
        else:
            source_ids=evidence_policy["source_ids"]
            question_policy=assess_request(request.question,evidence_ids=source_ids,approved_protocol=False)
            if question_policy["action"]!="allow_limited":
                response={"status":"escalation_required","reason":question_policy["reason"],"citations":[]}
            else:
                try:
                    generated=app.state.response_model.generate(request.question,documents,request.language)
                except RuntimeError as exc:
                    raise HTTPException(status_code=503,detail=str(exc)) from exc
                if not isinstance(generated,dict):
                    response={"status":"abstained","reason":"invalid_model_response_structure","citations":[]}
                else:
                    text=generated.get("text")
                    citations=generated.get("citation_ids")
                    safety=assess_response(text,citations,source_ids)
                    if safety["action"]!="allow_limited":
                        response={"status":"abstained","reason":safety["reason"],"citations":[]}
                    else:
                        response={"status":"answered","text":text,"citations":citations,
                                  "clinical_decision_support":False,"generation_mode":getattr(app.state.response_model,"mode","model_assisted_unvalidated")}
        record_audit(request.request_id,actor["role"],response["status"],len(response.get("citations",[])))
        app.state.idempotency[request.request_id]={"fingerprint":fingerprint,"response":response}
        if len(app.state.idempotency)>2048:
            app.state.idempotency.pop(next(iter(app.state.idempotency)))
        return response

    @app.get("/v1/audit/events")
    def audit_events(limit:int=100,actor:dict=Depends(require_roles("platform_admin","auditor"))):
        if not 1<=limit<=500:raise HTTPException(status_code=422,detail="limit must be between 1 and 500")
        rows=app.state.audit_db.execute(
            "SELECT timestamp,request_id_sha256,actor_role,outcome,source_count FROM assist_audit ORDER BY id DESC LIMIT ?",
            (limit,)).fetchall()
        events=[{"timestamp":r[0],"request_id_sha256":r[1],"actor_role":r[2],"outcome":r[3],"source_count":r[4]} for r in reversed(rows)]
        return {"events":events,"durable":db_path!=":memory:",
                "note":"Metadata only; raw prompts, generated text, source content and credentials are not stored."}
    return app

app=create_app()
