from project_50_executive_intelligence.engine import REQUIRED, build_executive_report, render_html


def fixtures():
    return {
        "ai_evaluation": {"case_count": 12, "metrics": {"citation_precision": 0.9, "abstention_accuracy": 0.95}},
        "data_quality": {"input_rows": 100, "accepted_rows": 96, "rejected_rows": 4},
        "forecast": {"series_evaluated": 12},
        "ai_governance": {"decision": "HOLD_FOR_HUMAN_REVIEW", "summary": {"passed": 3, "failed": 2}, "automated_release_authorization": False},
        "operational_ml": {"dataset": {"holdout_rows": 30}, "governance": {"decision": "HOLD_FOR_HUMAN_REVIEW", "automated_release_authorization": False}},
        "operations": {"incident_metrics": {"active_incidents": 2}},
        "incident_pipeline": {"project_46_incidents_considered": 2},
        "programme_scorecard": {"accepted_observations": 100, "indicator_scorecard": [{"indicator": "demo"}], "reporting_quality": {"mean_completeness_pct": 97.0}},
    }


def test_integrates_all_eight_evidence_domains_and_preserves_holds():
    report = build_executive_report(fixtures(), generated_at="2026-12-15T00:00:00Z")
    assert len(report["evidence_register"]) == 8
    assert report["overall_status"] == "HUMAN_REVIEW_REQUIRED"
    assert report["executive_snapshot"]["data_quality_acceptance_rate"] == 0.96
    assert report["controls"]["automated_release_authorized"] is False
    assert report["controls"]["funding_allocation_permitted"] is False
    assert any("incident" in item.lower() for item in report["management_attention"])


def test_missing_evidence_is_incomplete_not_a_pass():
    data = fixtures()
    data["operational_ml"] = None
    report = build_executive_report(data)
    assert report["overall_status"] == "INCOMPLETE"
    assert next(x for x in report["evidence_register"] if x["domain"] == "operational_ml")["status"] == "MISSING"
    assert any("missing" in item.lower() for item in report["management_attention"])


def test_invalid_quality_counts_fail_closed():
    data = fixtures()
    data["data_quality"] = {"input_rows": 5, "accepted_rows": 6, "rejected_rows": 0}
    try:
        build_executive_report(data)
    except ValueError as exc:
        assert "invalid" in str(exc)
    else:
        raise AssertionError("invalid quality counts should be rejected")


def test_html_escapes_untrusted_content_and_exposes_provenance():
    data = fixtures()
    data["programme_scorecard"]["indicator_scorecard"][0]["indicator"] = "<script>alert(1)</script>"
    html = render_html(build_executive_report(data))
    assert "&lt;script&gt;" in html
    assert "project_49_programme_performance/output/programme-scorecard.json" in html
    assert "Synthetic portfolio evidence" in html
