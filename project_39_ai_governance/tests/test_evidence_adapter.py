import pytest

from project_39_ai_governance.evidence_adapter import build_integrated_evidence
from project_39_ai_governance.governance import evaluate_release


def test_combines_project35_and_project38_evidence_without_inventing_lineage():
    p35 = {
        "dataset_id": "synthetic-health-v1",
        "dataset_version": "1.0",
        "retriever": "LocalRetriever lexical overlap baseline",
        "case_count": 10,
        "metrics": {"recall_at_k": 0.85, "abstention_accuracy": 0.95, "citation_precision": 0.92},
    }
    p38 = {"input_rows": 100, "accepted_rows": 96, "rejected_rows": 4, "duplicate_rows": 2}
    evidence = build_integrated_evidence(p35, p38, accountable_owner="ci-synthetic-review-owner")
    assert evidence["model_metrics"]["recall_at_k"] == 0.85
    assert evidence["data_quality"]["available_evidence"]["project38_accepted_rows"] == 96
    assert evidence["data_quality"]["lineage_coverage"] == 0.0
    assert "record_source_lineage" in evidence["data_quality"]["unavailable_controls"]
    report = evaluate_release(evidence)
    assert report["decision"] == "HOLD_FOR_HUMAN_REVIEW"
    assert report["automated_release_authorization"] is False


def test_rejects_inconsistent_project38_counts():
    with pytest.raises(ValueError, match="inconsistent"):
        build_integrated_evidence(
            {"metrics": {"recall_at_k": 0.8, "abstention_accuracy": 0.9, "citation_precision": 0.9}},
            {"input_rows": 10, "accepted_rows": 8, "rejected_rows": 1},
            accountable_owner="reviewer",
        )


def test_rejects_missing_project35_metrics():
    with pytest.raises(ValueError, match="missing metrics"):
        build_integrated_evidence(
            {"metrics": {"recall_at_k": 0.8}},
            {"input_rows": 0, "accepted_rows": 0, "rejected_rows": 0},
            accountable_owner="reviewer",
        )
