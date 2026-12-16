import json
import sqlite3

import pytest
from fastapi.testclient import TestClient

from project_41_platform.main import app, AUDIT_EVENTS, REQUESTS, LATENCY_MS, create_app


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("PLATFORM_TOKENS", json.dumps({
        "integration-test-token": "integration_engineer",
        "admin-test-token": "platform_admin",
        "read-test-token": "read_only",
        "auditor-test-token": "auditor",
    }))
    AUDIT_EVENTS.clear()
    REQUESTS.clear()
    LATENCY_MS.clear()
    return TestClient(app)


def auth(token="integration-test-token"):
    return {"Authorization": f"Bearer {token}"}


def test_liveness_is_public_and_reports_demo_mode(client):
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json()["mode"] == "synthetic-only"
    assert response.headers.get("x-request-id")


def test_readiness_fails_closed_without_auth_configuration(client, monkeypatch):
    monkeypatch.delenv("PLATFORM_TOKENS")
    response = client.get("/health/ready")
    assert response.status_code == 503


def test_interoperability_validation_requires_authorized_role(client):
    payload = {"resource": {"resourceType": "Patient", "id": "synthetic-1"}}
    assert client.post("/v1/fhir/validate", json=payload).status_code == 401
    assert client.post("/v1/fhir/validate", json=payload, headers=auth("read-test-token")).status_code == 403
    response = client.post("/v1/fhir/validate", json=payload, headers=auth())
    assert response.status_code == 200
    assert response.json()["valid"] is True


def test_audit_does_not_store_patient_payload_or_token(client):
    payload = {"resource": {"resourceType": "Patient", "id": "synthetic-private-id"}}
    response = client.post("/v1/fhir/validate", json=payload, headers=auth())
    assert response.status_code == 200
    audit = client.get("/v1/audit/events", headers=auth("admin-test-token")).json()
    serialized = json.dumps(audit)
    assert "synthetic-private-id" not in serialized
    assert "integration-test-token" not in serialized
    assert audit["durable"] is False


def test_read_only_can_read_metrics_but_cannot_validate(client):
    assert client.get("/metrics", headers=auth("read-test-token")).status_code == 200
    assert client.post("/v1/dhis2/validate", json={"payload": {}},
                       headers=auth("read-test-token")).status_code == 403


def test_hl7_invalid_message_is_audited_and_returns_422(client):
    response = client.post("/v1/hl7v2/parse", json={"message": "not-hl7"},
                           headers=auth())
    assert response.status_code == 422
    assert AUDIT_EVENTS[-1]["outcome"] == "invalid"


def test_audit_limit_is_bounded(client):
    assert client.get("/v1/audit/events?limit=501", headers=auth("admin-test-token")).status_code == 422


def test_explicit_identity_configuration_isolated_from_environment(tmp_path, monkeypatch):
    monkeypatch.setenv("PLATFORM_TOKENS", json.dumps({"environment-token": "platform_admin"}))
    isolated = TestClient(create_app(
        token_roles_config={"instance-token": "integration_engineer"},
        audit_database_path=str(tmp_path / "gateway-audit.sqlite3"),
    ))
    assert isolated.get("/health/ready").json()["authentication_configured"] is True
    assert isolated.post("/v1/fhir/validate", json={"resource": {"resourceType": "Patient"}},
                         headers=auth("environment-token")).status_code == 401
    assert isolated.post("/v1/fhir/validate", json={"resource": {"resourceType": "Patient"}},
                         headers=auth("instance-token")).status_code == 200


def test_audit_persists_across_application_instances(tmp_path):
    database = str(tmp_path / "durable-audit.sqlite3")
    tokens = {"integration-token": "integration_engineer", "audit-token": "auditor"}
    first = TestClient(create_app(token_roles_config=tokens, audit_database_path=database))
    response = first.post("/v1/fhir/validate", json={"resource": {"resourceType": "Patient"}},
                          headers=auth("integration-token"))
    assert response.status_code == 200
    assert response.headers["x-request-id"]
    second = TestClient(create_app(token_roles_config=tokens, audit_database_path=database))
    audit = second.get("/v1/audit/events", headers=auth("audit-token")).json()
    assert audit["durable"] is True
    assert len(audit["events"]) == 1
    assert audit["events"][0]["action"] == "fhir.validate"
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT COUNT(*) FROM gateway_audit_events").fetchone()[0] == 1


def test_gateway_instances_do_not_share_metrics_or_audit_buffers(tmp_path):
    tokens = {"integration-token": "integration_engineer", "audit-token": "auditor"}
    first = TestClient(create_app(token_roles_config=tokens, audit_database_path=str(tmp_path / "one.sqlite3")))
    second = TestClient(create_app(token_roles_config=tokens, audit_database_path=str(tmp_path / "two.sqlite3")))
    first.post("/v1/fhir/validate", json={"resource": {"resourceType": "Patient"}},
               headers=auth("integration-token"))
    first_metrics = first.get("/metrics", headers=auth("audit-token")).text
    second_metrics = second.get("/metrics", headers=auth("audit-token")).text
    assert "platform_http_requests_total" in first_metrics
    assert 'platform_http_requests_total{method="POST",path="/v1/fhir/validate"' not in second_metrics
