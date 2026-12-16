import pytest
from fastapi.testclient import TestClient
from project_45_observability.engine import assess, synthetic_events
from project_45_observability.api import app
client=TestClient(app)
def test_synthetic_assessment_detects_incidents_and_holds_remediation():
    report=assess(synthetic_events()); assert report["service_count"]==3 and report["incident_count"]>=2
    assert report["automated_remediation_authorized"] is False
    assert all(item["remediation_authorized"] is False for item in report["incidents"])
def test_healthy_window_has_no_incidents():
    rows=[{"service":"api","status_code":200,"latency_ms":100,"timestamp":"2026-12-15T00:00:00Z"} for _ in range(20)]
    report=assess(rows); assert report["incident_count"]==0
    assert report["control_decision"]=="NO_ALERT_IN_SYNTHETIC_WINDOW"
def test_invalid_status_rejected():
    with pytest.raises(ValueError,match="status_code"): assess([{"service":"api","status_code":700,"latency_ms":1,"timestamp":"now"}])
def test_patient_data_fields_rejected():
    with pytest.raises(ValueError,match="prohibited"): assess([{"service":"api","status_code":200,"latency_ms":1,"timestamp":"now","patient_id":"x"}])
def test_api_health_and_demo():
    assert client.get("/health").status_code==200
    response=client.get("/v1/demo/assessment"); assert response.status_code==200 and response.json()["event_count"]==300
def test_api_accepts_metadata_only_assessment():
    response=client.post("/v1/assessment",json={"events":[{"service":"demo","status_code":200,"latency_ms":20,"timestamp":"2026-12-15T00:00:00Z"}]})
    assert response.status_code==200

def test_api_rejects_patient_data_fields():
    response=client.post("/v1/assessment",json={"events":[{"service":"demo","status_code":200,"latency_ms":20,"timestamp":"2026-12-15T00:00:00Z","patient_id":"must-not-be-accepted"}]})
    assert response.status_code==422
