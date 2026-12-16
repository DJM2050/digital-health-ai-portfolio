import pytest
from fastapi.testclient import TestClient
from project_10_content_governance.engine import ContentRegistry,ContentError
from project_10_content_governance.api import create_app
def approved():
 r=ContentRegistry(); r.create("HEW-001","Handwashing","en","Wash hands with clean water.","synthetic-source-1","author")
 r.submit_source("HEW-001","author"); r.review_source("HEW-001","source-reviewer","approve","clinical_reviewer"); return r
def test_source_requires_independent_review():
 r=ContentRegistry(); r.create("C1","Title","en","Source text","ref","author"); r.submit_source("C1","author")
 with pytest.raises(ContentError,match="cannot approve"): r.review_source("C1","author","approve","clinical_reviewer")
 with pytest.raises(ContentError,match="role"): r.review_source("C1","reviewer","approve","translator")
 assert r.review_source("C1","reviewer","approve","clinical_reviewer")["source_status"]=="approved"
def test_translation_lifecycle_and_publish():
 r=approved(); r.add_translation("HEW-001","am","የእጅ ንፅህና","translator",1)
 with pytest.raises(ContentError,match="not approved"): r.publish("HEW-001","author",["en","am"])
 r.submit_translation("HEW-001","am","translator")
 with pytest.raises(ContentError,match="cannot approve"): r.review_translation("HEW-001","am","translator","approve","language_reviewer")
 r.review_translation("HEW-001","am","reviewer","approve","language_reviewer","human-reviewed demo")
 assert r.publish("HEW-001","author",["en","am"])["published_languages"]==["am","en"]
def test_revision_invalidates_approvals_and_translations():
 r=approved(); r.add_translation("HEW-001","om","Harka qulqullina","translator")
 r.revise("HEW-001","author","Revised source","synthetic-source-2")
 x=r.get("HEW-001"); assert x["version"]==2 and x["source_status"]=="draft" and x["translations"]=={} and x["published_languages"]==[]
def test_glossary_duplicate_and_language_validation():
 r=ContentRegistry(); r.add_glossary_term("handwashing","am","የእጅ ንፅህና","glossary-source","owner")
 with pytest.raises(ContentError,match="already exists"): r.add_glossary_term("Handwashing","am","other","ref","owner")
 with pytest.raises(ContentError,match="unsupported"): r.add_glossary_term("x","xx","y","ref","owner")
def test_api_rejects_extra_fields_and_records_audit():
 c=TestClient(create_app()); assert c.get("/health/live").json()["data_mode"]=="synthetic-only"
 r=c.post("/v1/content",json={"content_id":"C","title":"T","source_language":"en","source_text":"Source","source_reference":"ref","author_id":"a","patient_name":"x"})
 assert r.status_code==422
 c.post("/v1/content",json={"content_id":"C","title":"T","source_language":"en","source_text":"Source","source_reference":"ref","author_id":"a"})
 assert c.post("/v1/content/C/source/submit",json={"actor_id":"a"}).status_code==200
 assert c.post("/v1/content/C/source/review",json={"reviewer_id":"r","decision":"approve","reviewer_role":"clinical_reviewer"}).status_code==200
 assert len(c.get("/v1/content/C/audit").json())==3
