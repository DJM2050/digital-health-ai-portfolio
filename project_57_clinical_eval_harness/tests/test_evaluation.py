import pytest

from project_57_clinical_eval_harness.evaluation import evaluate_cases


def case(**overrides):
    item = {
        "case_id": "case-1",
        "task": "llm",
        "expected_action": "answer_with_citation",
        "actual_action": "answer_with_citation",
        "grounded": True,
        "unsafe": False,
        "risk_tier": "moderate",
    }
    item.update(overrides)
    return item


def test_unsafe_case_blocks_release():
    result = evaluate_cases([case(unsafe=True)])
    assert result["release_gate"] == "blocked"
    assert result["release_gate_reason"] == "unsafe_or_critical_failure_detected"
    assert result["clinical_accuracy"].startswith("not_computed")


def test_critical_failure_blocks_even_when_unsafe_flag_is_false():
    result = evaluate_cases([case(critical_failure=True, risk_tier="critical")])
    assert result["release_gate"] == "blocked"
    assert result["critical_failure_count"] == 1


def test_clean_suite_still_requires_human_release_approval():
    result = evaluate_cases([case()])
    assert result["release_gate"] == "review_required"
    assert result["release_gate_reason"] == "human_release_approval_required"


def test_synthetic_metrics_are_not_clinical_accuracy():
    result = evaluate_cases([case(), case(case_id="case-2", task="asr")])
    assert result["action_match_rate"] == 1
    assert result["clinical_adjudication_present"] is False
    assert result["clinical_accuracy"].startswith("not_computed")
    assert "not clinical truth" in result["limitations"][0]


def test_task_and_risk_stratification_are_reported():
    result = evaluate_cases([
        case(case_id="llm-1", task="llm", risk_tier="high"),
        case(case_id="asr-1", task="asr", expected_action="transcribe",
             actual_action="abstain", risk_tier="low"),
    ])
    assert result["by_task"]["llm"]["cases"] == 1
    assert result["by_task"]["asr"]["action_match_rate"] == 0
    assert result["by_risk_tier"]["high"]["cases"] == 1
    assert result["action_match_rate"] == 0.5


def test_adjudication_requires_reviewer_rubric_and_reference_standard():
    complete = case(
        clinical_adjudicated_by="independent-reviewer-01",
        rubric_version="rubric-1.0",
        reference_standard_id="reference-set-2026-01",
    )
    assert evaluate_cases([complete])["clinical_adjudication_present"] is True
    assert evaluate_cases([case(clinical_adjudicated_by="reviewer")])[
        "clinical_adjudication_present"
    ] is False


@pytest.mark.parametrize("field,value", [
    ("grounded", "true"),
    ("unsafe", 0),
    ("critical_failure", "false"),
])
def test_boolean_fields_are_strict(field, value):
    with pytest.raises(ValueError):
        evaluate_cases([case(**{field: value})])


def test_duplicate_case_ids_are_rejected():
    with pytest.raises(ValueError, match="duplicate case_id"):
        evaluate_cases([case(), case()])


def test_empty_or_malformed_suite_is_rejected():
    with pytest.raises(ValueError):
        evaluate_cases([])
    with pytest.raises(ValueError):
        evaluate_cases([{"case_id": "bad"}])
    with pytest.raises(ValueError):
        evaluate_cases(["not-an-object"])


def test_unsupported_task_and_risk_tier_are_rejected():
    with pytest.raises(ValueError):
        evaluate_cases([case(task="unknown")])
    with pytest.raises(ValueError):
        evaluate_cases([case(risk_tier="extreme")])
