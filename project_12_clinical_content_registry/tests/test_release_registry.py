import pytest
from fastapi.testclient import TestClient
from project_12_clinical_content_registry.engine import ClinicalContentRegistry,ReleaseError
from project_12_clinical_content_registry.api import create_app
def create(r,rid,version,start="2026-01-01T00:00:00Z",end=None):
 return r.create(rid,"HEW-REF-01",version,"am","Health information","Synthetic approved-content example","source-ref-"+rid,"author",start,end)
def approve(r,rid):
 r.submit(rid,"author"); return r.review(rid,"reviewer","approve","clinical_content_owner","approval-"+rid)
def test_approval_requires_independent_authorized_reviewer():
 r=ClinicalContentRegistry(); create(r,"r1",1); r.submit("r1","author")
 with pytest.raises(ReleaseError,match="cannot approve"): r.review("r1","author","approve","clinical_content_owner","a")
 with pytest.raises(ReleaseError,match="not permitted"): r.review("r1","reviewer","approve","translator","a")
 assert r.review("r1","reviewer","approve","clinical_content_owner","approval-r1")["status"]=="approved"
def test_effective_date_gates_current_release():
 r=ClinicalContentRegistry(); create(r,"r1",1,"2026-05-01T00:00:00Z"); approve(r,"r1")
 with pytest.raises(ReleaseError,match="no effective"): r.get_current("HEW-REF-01","am","2026-04-30T23:59:59Z")
 assert r.get_current("HEW-REF-01","am","2026-05-01T00:00:00Z")["release_id"]=="r1"
def test_scheduled_release_and_expiry():
 r=ClinicalContentRegistry(); create(r,"r1",1,"2027-01-01T00:00:00Z","2027-02-01T00:00:00Z"); approve(r,"r1")
 assert r.activate("r1","publisher","2026-12-01T00:00:00Z")["status"]=="scheduled"
 assert r.get_current("HEW-REF-01","am","2027-01-15T00:00:00Z")["release_id"]=="r1"
 with pytest.raises(ReleaseError,match="no effective"): r.get_current("HEW-REF-01","am","2027-02-01T00:00:00Z")
def test_rollback_restores_prior_approved_immutable_release():
 r=ClinicalContentRegistry(); create(r,"r1",1); approve(r,"r1"); r.activate("r1","publisher","2026-01-02T00:00:00Z")
 create(r,"r2",2); approve(r,"r2"); r.activate("r2","publisher","2026-01-03T00:00:00Z")
 assert r.get_current("HEW-REF-01","am","2026-01-04T00:00:00Z")["release_id"]=="r2"
 r.rollback("HEW-REF-01","am","r1","incident-commander","release regression")
 assert r.get_current("HEW-REF-01","am","2026-01-04T00:00:00Z")["release_id"]=="r1"
 assert r.audit("r1")[-1]["action"]=="rollback_activated"
def test_rejects_invalid_date_window_and_cross_content_rollback():
 r=ClinicalContentRegistry()
 with pytest.raises(ReleaseError): create(r,"bad",1,"2026-02-01T00:00:00Z","2026-01-01T00:00:00Z")
 create(r,"r1",1); approve(r,"r1")
 with pytest.raises(ReleaseError,match="does not match"): r.rollback("other","am","r1","operator","wrong target")
def test_api_strict_schema_and_audit():
 c=TestClient(create_app()); assert c.get("/health/live").json()["clinical_validation"]=="not_performed"
 payload={"release_id":"r1","content_id":"c1","content_version":1,"language":"en","title":"Title","body":"Text","source_reference":"ref","author_id":"a","effective_from":"2026-01-01T00:00:00Z","extra":"no"}
 assert c.post("/v1/releases",json=payload).status_code==422
 payload.pop("extra"); assert c.post("/v1/releases",json=payload).status_code==201
 assert c.post("/v1/releases/r1/submit",json={"actor_id":"a"}).status_code==200
 assert c.post("/v1/releases/r1/review",json={"reviewer_id":"r","decision":"approve","role":"clinical_content_owner","approval_reference":"approved-ref"}).status_code==200
 assert len(c.get("/v1/releases/r1/audit").json())==3
