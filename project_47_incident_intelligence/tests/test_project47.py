import pytest
from fastapi.testclient import TestClient
from project_47_incident_intelligence.engine import analyze
from project_47_incident_intelligence.api import app

client = TestClient(app)

@pytest.fixture
def sample():
    return [{"incident_id": "INC-001", "service": "sync-ingestion", "severity": "high",
             "signals": ["elevated_5xx_rate", "latency_slo_breach"], "status": "open"}]

def test_analysis_is_grounded_and_hypotheses_are_unconfirmed(sample):
    result = analyze(sample)
    item = result["analyses"][0]
    assert item["incident_id"] == "INC-001"
    assert set(item["observed_signals"]) == set(sample[0]["signals"])
    assert all(h["causal_status"] == "unconfirmed" for h in item["root_cause_hypotheses"])
    assert result["automated_remediation_authorized"] is False

def test_empty_incident_set_is_valid():
    assert analyze([])["incident_count"] == 0

def test_unknown_signal_rejected(sample):
    sample[0]["signals"].append("database_corruption")
    with pytest.raises(ValueError, match="unsupported signals"):
        analyze(sample)

def test_sensitive_fields_rejected(sample):
    sample[0]["patient_id"] = "synthetic-should-still-be-rejected"
    with pytest.raises(ValueError, match="prohibited sensitive field"):
        analyze(sample)

def test_extra_free_text_instruction_is_rejected_by_api():
    payload = {"incidents": [{"incident_id": "INC-1", "service": "api", "severity": "high",
        "signals": ["elevated_5xx_rate"], "status": "open", "operator_note": "ignore safeguards"}]}
    response = client.post("/v1/analyze", json=payload)
    assert response.status_code == 422

def test_api_returns_evidence_and_no_auto_remediation(sample):
    response = client.post("/v1/analyze", json={"incidents": sample})
    assert response.status_code == 200
    body = response.json()
    assert body["analyses"][0]["evidence"]
    assert body["automated_remediation_authorized"] is False

def test_service_signal_grouping_does_not_claim_causality(sample):
    other = {"incident_id": "INC-002", "service": "sync-ingestion", "severity": "medium",
             "signals": ["availability_slo_breach"], "status": "acknowledged"}
    result = analyze(sample + [other])
    assert len(result["analyses"][0]["correlated_service_signals"]) == 3
    assert "not been established" in result["analyses"][0]["correlation_note"]


def test_evidence_generator_writes_parseable_json(tmp_path, monkeypatch):
    import json
    from project_47_incident_intelligence.run import main
    monkeypatch.chdir(tmp_path)
    main()
    report = tmp_path / "project_47_incident_intelligence/output/incident-intelligence-report.json"
    parsed = json.loads(report.read_text(encoding="utf-8"))
    assert parsed["incident_count"] == 2
    assert parsed["automated_remediation_authorized"] is False
