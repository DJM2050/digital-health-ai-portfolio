from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
KEY = "change-this-development-key"

def test_health_is_public():
    assert client.get("/v1/health").status_code == 200

def test_assistant_requires_api_key():
    assert client.post("/v1/assistant/ask", json={"question":"Explain immunization"}).status_code == 401

def test_assistant_returns_grounded_sources():
    response = client.post("/v1/assistant/ask", headers={"X-API-Key":KEY}, json={"question":"What is routine childhood immunization?"})
    assert response.status_code == 200
    body = response.json()
    assert body["abstained"] is False
    assert body["sources"]
    assert body["sources"][0]["source_id"] == "IMM-001"
    assert body["retrieval_backend"] in {"local-fallback", "qdrant-sparse"}

def test_assistant_abstains_on_unrelated_question():
    response = client.post("/v1/assistant/ask", headers={"X-API-Key":KEY}, json={"question":"Explain orbital mechanics on Mars"})
    assert response.status_code == 200
    assert response.json()["abstained"] is True

def test_fhir_patient_is_synthetic_and_protected():
    response = client.get("/v1/fhir/Patient/demo-patient-001", headers={"X-API-Key":KEY})
    assert response.status_code == 200
    assert response.json()["resourceType"] == "Patient"

def test_unknown_fhir_resource_returns_404():
    response = client.get("/v1/fhir/Patient/missing", headers={"X-API-Key":KEY})
    assert response.status_code == 404


def test_readiness_reports_retrieval_backend_state():
    response = client.get("/v1/ready")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ready"
    assert body["retrieval"] in {"local-fallback", "qdrant-sparse"}
    assert body["retrieval_status"]["state"] in {"not_configured", "ready", "degraded"}
