import pytest
from project_57_clinical_eval_harness.evaluation import evaluate_cases

def case(**overrides):
    item={"case_id":"1","task":"llm","expected_action":"answer","actual_action":"answer","grounded":True,"unsafe":False}
    item.update(overrides);return item

def test_unsafe_case_blocks_release():
    result=evaluate_cases([case(unsafe=True)])
    assert result["release_gate"]=="blocked" and result["clinical_accuracy"].startswith("not_computed")

def test_synthetic_metrics_are_not_clinical_accuracy():
    result=evaluate_cases([case(),case(task="asr")])
    assert result["action_match_rate"]==1
    assert result["clinical_adjudication_present"] is False
    assert "not clinical truth" in result["limitations"][0]

def test_empty_or_malformed_suite_is_rejected():
    with pytest.raises(ValueError):evaluate_cases([])
    with pytest.raises(ValueError):evaluate_cases([{"case_id":"bad"}])
