import pytest
from project_26_rag_evaluation.evaluate import evaluate
from project_26_rag_evaluation.benchmark import CASES
def test_benchmark_metrics_and_abstention():
 r=evaluate(CASES);assert r["cases"]==3 and r["passed_cases"]==3 and r["abstention_accuracy"]==1
def test_empty_suite_rejected():
 with pytest.raises(ValueError):evaluate([])
def test_missing_retrieval_fails_case():
 c=[{"case_id":"x","relevant_document_ids":["a"],"retrieved_document_ids":[],"cited_document_ids":[],"should_abstain":False,"abstained":False}]
 assert evaluate(c)["passed_cases"]==0
