from project_57_clinical_eval_harness.integration import run_cross_project_smoke

def test_projects_52_to_64_integrate_with_synthetic_contracts():
    report=run_cross_project_smoke()
    assert report["all_smoke_checks_passed"] is True
    assert report["projects_covered"]==[str(x) for x in range(52,65)]
    assert len(report["results"])==13
    assert "clinical validation" in report["not_executed"]
    assert report["data_scope"]=="synthetic fixtures only"
