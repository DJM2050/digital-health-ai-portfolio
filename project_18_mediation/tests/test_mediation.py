import pytest
from fastapi.testclient import TestClient
from project_18_mediation.router import MediationGateway,MediationError
from project_18_mediation.api import create_app
def configured(handler=None,attempts=3):
 g=MediationGateway(); g.register_adapter("adapter",handler or (lambda e:{"ok":True}))
 g.register_route("route-a","adapter",["encounter","referral"],attempts)
 return g
def test_dispatch_carries_correlation_and_adapter_envelope():
 seen=[]; g=configured(lambda e:seen.append(e) or {"accepted":True})
 r=g.dispatch("route-a","encounter",{"event":"synthetic"},"eCHIS-demo","key-1","corr-123")
 assert r["status"]=="delivered" and seen[0]["correlation_id"]=="corr-123"
 assert g.get_message(r["message_id"])["payload"]=={"event":"synthetic"}
def test_idempotent_delivery_and_conflicting_key_rejected():
 g=configured(); a=g.dispatch("route-a","referral",{"id":1},"source","key")
 b=g.dispatch("route-a","referral",{"id":1},"source","key")
 assert b["duplicate"] and b["message_id"]==a["message_id"]
 with pytest.raises(MediationError,match="different message"): g.dispatch("route-a","referral",{"id":2},"source","key")
def test_retry_then_success_and_attempt_history():
 calls={"n":0}
 def flaky(e):
  calls["n"]+=1
  if calls["n"]==1: raise TimeoutError("temporary downstream outage")
  return {"accepted":True}
 g=configured(flaky,2); first=g.dispatch("route-a","encounter",{},"source","k")
 assert first["status"]=="retryable" and first["attempts"]==1
 second=g.retry(first["message_id"])
 assert second["status"]=="delivered" and second["attempts"]==2
 assert len(g.get_message(first["message_id"])["attempt_history"])==2
def test_exhausted_retry_goes_to_dead_letter_and_manual_replay():
 g=configured(lambda e:(_ for _ in ()).throw(ConnectionError("offline")),2)
 first=g.dispatch("route-a","encounter",{},"source","k")
 second=g.retry(first["message_id"])
 assert second["status"]=="dead_lettered" and len(g.list_dead_letters())==1
 with pytest.raises(MediationError,match="retry limit"): g.retry(first["message_id"])
def test_route_controls_and_payload_type_fail_closed():
 g=configured(); g.set_route_active("route-a",False)
 with pytest.raises(MediationError,match="inactive"): g.dispatch("route-a","encounter",{},"s","k")
 g.set_route_active("route-a",True)
 with pytest.raises(MediationError,match="not allowed"): g.dispatch("route-a","other",{},"s","k")
 with pytest.raises(MediationError,match="object"): g.dispatch("route-a","encounter",[],"s","k")
def test_api_route_dispatch_retry_and_strict_request_schema():
 c=TestClient(create_app())
 assert c.get("/health/live").json()["external_adapters_connected"] is False
 assert c.post("/v1/routes",json={"route_id":"r","adapter":"synthetic-echo","message_types":["encounter"]}).status_code==201
 bad=c.post("/v1/messages",json={"route_id":"r","message_type":"encounter","payload":{},"source_system":"src","idempotency_key":"k","unexpected":1})
 assert bad.status_code==422
 r=c.post("/v1/messages",json={"route_id":"r","message_type":"encounter","payload":{"id":"SYN-1"},"source_system":"eCHIS-demo","idempotency_key":"k","correlation_id":"trace-1"})
 assert r.status_code==202 and r.json()["status"]=="delivered"
 assert c.get("/v1/messages/"+r.json()["message_id"]).json()["correlation_id"]=="trace-1"
 assert c.get("/v1/dead-letters").json()==[]
