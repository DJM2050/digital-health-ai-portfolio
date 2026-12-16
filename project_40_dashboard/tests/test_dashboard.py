import pytest

from project_40_dashboard.dashboard import build_payload


def valid_inputs():
    return (
        {"case_count": 10, "metrics": {
            "recall_at_k": 0.8, "precision_at_k": 0.6, "mrr": 0.7,
            "citation_precision": 0.9, "abstention_accuracy": 0.95,
        }},
        {"input_rows": 100, "accepted_rows": 96, "rejected_rows": 4},
        {"series_evaluated": 3, "results": [
            {"region": "North", "indicator": "anc4", "metrics": {"mae": 1.2, "rmse": 1.4, "wape_pct": 2.1}}
        ]},
        {"generated_at": "2026-12-15T00:00:00+00:00", "decision": "HOLD_FOR_HUMAN_REVIEW",
         "summary": {"passed": 7, "failed": 2}, "controls": [],
         "limitations": ["synthetic"], "automated_release_authorization": False},
    )


def test_builds_consolidated_dashboard_payload():
    payload = build_payload(*valid_inputs())
    assert payload["kpis"]["data_acceptance_rate"] == 0.96
    assert payload["kpis"]["governance_controls_failed"] == 2
    assert payload["governance"]["automated_release_authorization"] is False
    assert payload["evidence_class"] == "synthetic_portfolio_demo"


def test_rejects_inconsistent_data_quality_counts():
    ai, quality, forecast, governance = valid_inputs()
    quality["accepted_rows"] = 97
    with pytest.raises(ValueError, match="inconsistent"):
        build_payload(ai, quality, forecast, governance)


def test_rejects_missing_ai_metrics():
    ai, quality, forecast, governance = valid_inputs()
    del ai["metrics"]["citation_precision"]
    with pytest.raises(ValueError, match="missing"):
        build_payload(ai, quality, forecast, governance)
