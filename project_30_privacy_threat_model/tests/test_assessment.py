import pytest
from project_30_privacy_threat_model.assessment import assess
def test_assessment_has_stride_and_open_questions():
 r=assess([{"name":"x","source":"a","destination":"b","data_classification":"sensitive","purpose":"test"}])
 assert len(r["threats"])==6 and r["assessment_sha256"] and r["open_questions"]
def test_missing_flow_and_bad_retention_rejected():
 with pytest.raises(ValueError):assess([])
 with pytest.raises(ValueError):assess([{"name":"x","source":"a","destination":"b","data_classification":"public","purpose":"x"}],-1)
