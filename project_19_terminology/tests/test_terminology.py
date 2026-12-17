import pytest
from fastapi.testclient import TestClient
from project_19_terminology.service import TerminologyService,TerminologyError
from project_19_terminology.api import create_app
def test_exact_code_mapping_returns_versioned_target():
 s=TerminologyService(); r=s.resolve("SYN-ECHIS","ANC1")
 assert r["outcome"]=="exact" and r["mapping"]["target_code"]=="ANC_FIRST_CONTACT"
 assert r["mapping"]["map_version"]>=1
def test_display_fallback_reports_ambiguous_instead_of_guessing():
 s=TerminologyService(); r=s.resolve("UNKNOWN-SYSTEM","UNKNOWN-CODE","Antenatal first contact")
 assert r["outcome"]=="ambiguous" and len(r["candidates"])==2 and r["mapping"] is None
def test_unmapped_code_creates_deduplicated_review_item():
 s=TerminologyService(); a=s.resolve("SYN-NEW","XYZ9","Unknown indicator"); b=s.resolve("SYN-NEW","XYZ9","Unknown indicator")
 assert a["outcome"]=="unmapped" and a["review_queue_id"]==b["review_queue_id"]
 assert len(s.list_review_queue())==1
def test_reviewer_maps_unmapped_code_and_closes_queue():
 s=TerminologyService(); r=s.resolve("SYN-NEW","XYZ9","New synthetic indicator")
 out=s.resolve_review(r["review_queue_id"],"SYN-INDICATOR","NEW_INDICATOR","New indicator","approved-demo-reference","reviewer-1")
 assert out["queue_item"]["status"]=="mapped"
 assert s.resolve("SYN-NEW","XYZ9")["outcome"]=="exact"
def test_duplicate_mapping_and_closed_queue_rejected():
 s=TerminologyService()
 with pytest.raises(TerminologyError,match="already exists"): s.add_mapping("SYN-ECHIS","ANC1","x","T","C","y","ref","reviewer")
 r=s.resolve("SYN-NEW","ABC","Example"); out=s.resolve_review(r["review_queue_id"],"T","C","Target","ref","reviewer")
 with pytest.raises(TerminologyError,match="not open"): s.resolve_review(r["review_queue_id"],"T","D","Other","ref","reviewer")
def test_api_strict_schema_and_three_outcomes():
 c=TestClient(create_app()); assert c.get("/health/live").json()["official_terminology_service"] is False
 assert c.post("/v1/resolve",json={"source_system":"SYN-ECHIS","source_code":"ANC1"}).json()["outcome"]=="exact"
 assert c.post("/v1/resolve",json={"source_system":"UNKNOWN","source_code":"X","source_display":"Antenatal first contact"}).json()["outcome"]=="ambiguous"
 r=c.post("/v1/resolve",json={"source_system":"NEW","source_code":"X","extra":True}); assert r.status_code==422
