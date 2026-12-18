"""Fail-closed, injectable orchestration API with metadata-only audit records."""
from __future__ import annotations
import hashlib
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from project_62_safety_guardrails_clinical_qa.guardrails import assess_request,assess_response

class Strict(BaseModel):
    model_config=ConfigDict(extra="forbid")
class AssistRequest(Strict):
    request_id:str=Field(min_length=8,max_length=128)
    question:str=Field(min_length=3,max_length=4000)
    language:str=Field(pattern="^(en|am|om|ti)$")
class Retriever:
    def retrieve(self,question:str,language:str)->list[dict]:return []
class ResponseModel:
    def generate(self,question:str,documents:list[dict],language:str)->dict:
        raise RuntimeError("model provider is not configured")

def create_app(retriever=None,response_model=None):
    app=FastAPI(title="Project 59 — HEP Assist-Style API Orchestration",version="0.1.0")
    app.state.retriever=retriever or Retriever();app.state.response_model=response_model or ResponseModel()
    app.state.audit=[];app.state.idempotency={}
    @app.get("/health/live")
    def health():return {"status":"ok","data_mode":"synthetic-only","external_model_connected":False}
    @app.post("/v1/assist")
    def assist(request:AssistRequest):
        fingerprint=hashlib.sha256(request.question.encode("utf-8")).hexdigest()
        prior=app.state.idempotency.get(request.request_id)
        if prior:
            if prior["fingerprint"]!=fingerprint:raise HTTPException(status_code=409,detail="request_id reused with different request")
            return prior["response"]
        preflight=assess_request(request.question,evidence_ids=[],approved_protocol=False)
        if preflight["action"] in {"block","human_review_required"} and preflight["reason"]!="no_approved_source_evidence":
            return {"status":"escalation_required","action":preflight["action"],"reason":preflight["reason"],"citations":[]}
        documents=app.state.retriever.retrieve(request.question,request.language)
        source_ids=[str(x.get("source_id","")) for x in documents if x.get("source_id")]
        if not source_ids:
            response={"status":"abstained","reason":"no_retrieved_source_evidence","citations":[]}
        else:
            policy=assess_request(request.question,evidence_ids=source_ids,approved_protocol=False)
            if policy["action"]!="allow_limited":
                response={"status":"escalation_required","reason":policy["reason"],"citations":[]}
            else:
                try:generated=app.state.response_model.generate(request.question,documents,request.language)
                except RuntimeError as exc:raise HTTPException(status_code=503,detail=str(exc)) from exc
                citations=generated.get("citation_ids",[])
                safety=assess_response(generated.get("text",""),citations,source_ids)
                if safety["action"]!="allow_limited":
                    response={"status":"abstained","reason":safety["reason"],"citations":[]}
                else:
                    response={"status":"answered","text":generated["text"],"citations":citations,
                      "clinical_decision_support":False}
        app.state.audit.append({"request_id":request.request_id,"action":response["status"],
          "source_ids":response.get("citations",[]),"prompt_stored":False})
        app.state.idempotency[request.request_id]={"fingerprint":fingerprint,"response":response}
        return response
    return app

app=create_app()
