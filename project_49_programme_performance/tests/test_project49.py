import pytest
from fastapi.testclient import TestClient
from project_38_public_health_analytics.generate_data import generate_rows
from project_49_programme_performance.engine import build_scorecard
from project_49_programme_performance.api import app

client = TestClient(app)

def test_scorecard_expected_synthetic_coverage():
    report = build_scorecard(generate_rows())
    assert report["accepted_observations"] == 1440
    assert len(report["indicator_scorecard"]) == 3
    assert len({x["region"] for x in report["regional_performance"]}) == 4
    assert report["rejected_observations"] == 0

def test_regional_variation_is_explicitly_non_causal():
    report = build_scorecard(generate_rows())
    assert len(report["regional_variation"]) == 3
    assert all("cannot be inferred" in x["interpretation"] for x in report["regional_variation"])

def test_duplicate_rows_are_rejected():
    row = generate_rows(12)[0]
    report = build_scorecard([row, row.copy()])
    assert report["accepted_observations"] == 1
    assert report["rejected_observations"] == 1

def test_invalid_rows_are_rejected():
    row = generate_rows(12)[0].copy()
    row["reported_value"] = "not-a-number"
    report = build_scorecard([row])
    assert report["accepted_observations"] == 0
    assert report["rejected_observations"] == 1

def test_empty_dataset_returns_safe_zero_metrics():
    report = build_scorecard([])
    assert report["data_acceptance_rate"] == 0
    assert report["indicator_scorecard"] == []

def test_api_rejects_undeclared_fields():
    row = generate_rows(12)[0]
    row["patient_id"] = "synthetic-prohibited"
    response = client.post("/v1/scorecard", json={"observations": [row]})
    assert response.status_code == 422

def test_api_scorecard_endpoint():
    response = client.post("/v1/scorecard", json={"observations": generate_rows(12)[:12]})
    assert response.status_code == 200
    assert response.json()["accepted_observations"] == 12
