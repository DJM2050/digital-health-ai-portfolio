from project_61_sovereign_ai_eaii_moh.readiness import REQUIRED_CONTROLS,evaluate_readiness

def test_empty_evidence_fails_closed():
    result=evaluate_readiness({})
    assert result["ready_for_authorized_deployment"] is False
    assert len(result["missing_controls"])==len(REQUIRED_CONTROLS)

def test_all_documented_controls_only_reach_authorized_review():
    result=evaluate_readiness({key:True for key in REQUIRED_CONTROLS})
    assert result["ready_for_authorized_deployment"] is True
    assert result["institutional_endorsement"]=="not_claimed"
    assert result["deployment_performed"] is False

def test_one_missing_approval_blocks_readiness():
    evidence={key:True for key in REQUIRED_CONTROLS};evidence["data_controller_approval"]=False
    assert not evaluate_readiness(evidence)["ready_for_authorized_deployment"]
