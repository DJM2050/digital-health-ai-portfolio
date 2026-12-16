import copy
import json
from pathlib import Path

import pytest

from project_39_ai_governance.governance import audit_event, evaluate_release


SAMPLE = json.loads((Path(__file__).parents[1] / "sample_evidence.json").read_text())


def test_sample_is_eligible_for_human_approval_not_auto_release():
    report = evaluate_release(SAMPLE)
    assert report["decision"] == "ELIGIBLE_FOR_HUMAN_APPROVAL"
    assert report["automated_release_authorization"] is False
    assert report["summary"]["failed"] == 0
    assert len(report["required_human_approvals"]) == 3


def test_low_recall_blocks_release():
    evidence = copy.deepcopy(SAMPLE)
    evidence["model_metrics"]["recall_at_k"] = 0.2
    report = evaluate_release(evidence)
    assert report["decision"] == "HOLD_FOR_HUMAN_REVIEW"
    assert "AI-MET-001" in {x["control_id"] for x in report["controls"] if x["status"] == "FAIL"}


def test_open_critical_incident_blocks_release():
    evidence = copy.deepcopy(SAMPLE)
    evidence["incidents"].append({"id": "INC-CRIT", "severity": "critical", "status": "open"})
    assert evaluate_release(evidence)["decision"] == "HOLD_FOR_HUMAN_REVIEW"


def test_missing_owner_blocks_release():
    evidence = copy.deepcopy(SAMPLE)
    evidence["accountable_owner"] = ""
    assert evaluate_release(evidence)["decision"] == "HOLD_FOR_HUMAN_REVIEW"


@pytest.mark.parametrize("value", [-0.1, 1.1, "not-a-number"])
def test_invalid_metric_is_rejected(value):
    evidence = copy.deepcopy(SAMPLE)
    evidence["model_metrics"]["recall_at_k"] = value
    with pytest.raises(ValueError):
        evaluate_release(evidence)


def test_audit_event_requires_actor_and_target():
    with pytest.raises(ValueError):
        audit_event("approve", "", "model-v1", "approved")


def test_audit_event_is_structured():
    event = audit_event("review", "reviewer-1", "model-v1", "hold", "2026-12-15T10:00:00Z")
    assert event["actor"] == "reviewer-1"
    assert event["target"] == "model-v1"
