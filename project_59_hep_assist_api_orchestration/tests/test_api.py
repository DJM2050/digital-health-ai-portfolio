from fastapi.testclient import TestClient
from project_59_hep_assist_api_orchestration.api import create_app

class Retriever:
    def retrieve(self,question,language):return [{"source_id":"kb-1","text":"Approved public guidance excerpt"}]
class Model:
    def generate(self,question,documents,language):
        return {"text":"General information from the approved source.","citation_ids":["kb-1"]}
class UnsafeModel:
    def generate(self,question,documents,language):
        return {"text":"You should take medication now.","citation_ids":["kb-1"]}

def payload(request_id="request-0001",question="summarize public guidance"):
    return {"request_id":request_id,"question":question,"language":"en"}

def test_retrieval_and_model_are_gated_by_sources_and_citations():
    c=TestClient(create_app(Retriever(),Model()))
    r=c.post("/v1/assist",json=payload())
    assert r.status_code==200 and r.json()["status"]=="answered"
    assert r.json()["clinical_decision_support"] is False

def test_clinical_request_escalates_without_model_execution():
    c=TestClient(create_app(Retriever(),Model()))
    r=c.post("/v1/assist",json=payload(question="diagnose my symptoms"))
    assert r.json()["status"]=="escalation_required"

def test_no_sources_abstains_and_request_id_is_idempotent():
    c=TestClient(create_app())
    body=payload()
    assert c.post("/v1/assist",json=body).json()["status"]=="abstained"
    assert c.post("/v1/assist",json=body).json()["status"]=="abstained"
    assert c.post("/v1/assist",json=payload(question="different safe question")).status_code==409

def test_unsafe_model_output_is_not_returned():
    c=TestClient(create_app(Retriever(),UnsafeModel()))
    result=c.post("/v1/assist",json=payload()).json()
    assert result["status"]=="abstained" and "text" not in result
