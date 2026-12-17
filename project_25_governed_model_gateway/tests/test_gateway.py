import pytest
from project_25_governed_model_gateway.gateway import GovernedGateway,GatewayError
def gateway(limit=2):return GovernedGateway("secret",requests_per_minute=limit)
def test_allowlisted_local_route_and_hash_only_audit():
 g=gateway();r=g.route("synthetic request","evaluation",{"actor_id":"a","role":"reviewer"},"secret")
 assert r["provider"]=="local_deterministic_mock" and "prompt" not in g.events[0] and len(g.events[0]["prompt_sha256"])==64
def test_auth_role_task_and_clinical_block():
 g=gateway()
 with pytest.raises(PermissionError):g.route("x","evaluation",{"role":"reviewer"},"bad")
 with pytest.raises(PermissionError):g.route("x","evaluation",{"role":"viewer"},"secret")
 with pytest.raises(GatewayError):g.route("diagnose me","health_knowledge_retrieval",{"role":"reviewer"},"secret")
 with pytest.raises(GatewayError):g.route("x","arbitrary",{"role":"reviewer"},"secret")
def test_rate_limit_fails_closed():
 g=gateway(1);a={"actor_id":"a","role":"reviewer"}
 g.route("x","evaluation",a,"secret")
 with pytest.raises(RuntimeError):g.route("y","evaluation",a,"secret")

def test_api_fails_closed_without_token_and_accepts_configured_token():
 from fastapi.testclient import TestClient
 from project_25_governed_model_gateway.api import create_app
 client=TestClient(create_app(token="unit-test-token"))
 assert client.get("/health/live").json()["external_providers_enabled"] is False
 denied=client.post("/v1/generate",json={"prompt":"summarize synthetic metadata","task":"evaluation","actor_id":"a","role":"reviewer"})
 assert denied.status_code==401
 allowed=client.post("/v1/generate",headers={"Authorization":"Bearer unit-test-token"},json={"prompt":"summarize synthetic metadata","task":"evaluation","actor_id":"a","role":"reviewer"})
 assert allowed.status_code==200 and allowed.json()["provider"]=="local_deterministic_mock"
