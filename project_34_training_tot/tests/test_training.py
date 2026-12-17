import pytest
from project_34_training_tot.training import MODULES,lms_event,cohort_summary,score_assessment
def test_curriculum_and_completion_summary():
 e=[lms_event("moodle","u1","M1","enrolled","2026-01-01"),lms_event("moodle","u1","M1","completed","2026-01-02")]
 s=cohort_summary(e);assert len(MODULES)==5 and s[0]["completion_pct"]==100
def test_assessment_threshold():
 assert score_assessment({"a":1},{"a":1})["passed"]
 assert not score_assessment({"a":0},{"a":1})["passed"]
def test_lms_adapter_rejects_unknowns():
 with pytest.raises(ValueError):lms_event("canvas","u","M1","started","now")
 with pytest.raises(ValueError):lms_event("moodle","u","bad","started","now")

def test_lms_event_requires_learner_and_timestamp():
 with pytest.raises(ValueError):lms_event("moodle","","M1","started","now")
 with pytest.raises(ValueError):lms_event("moodle","u","M1","started","")
