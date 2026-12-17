from fastapi.testclient import TestClient
import pytest
from project_38_public_health_analytics.generate_data import generate_rows
from project_38_public_health_analytics.pipeline import run_etl
from project_20_data_quality.service import DataQualityObservatory, ObservatoryError, default_lineage
from project_20_data_quality.api import create_app

def summary_for(rows,tmp_path): return run_etl(rows,tmp_path/"etl.sqlite")

def test_clean_batch_scores_dimensions_and_full_lineage(tmp_path):
    rows=generate_rows(12); summary=summary_for(rows,tmp_path)
    report=DataQualityObservatory().assess(rows,summary,default_lineage(),"clean-001")
    assert report["finding_count"]==0
    assert report["dimension_scores"]["lineage"]==1.0
    assert report["metrics"]["accepted_rows"]==len(rows)

def test_anomalies_are_reported_without_mutating_source_rows(tmp_path):
    rows=generate_rows(12); original=[r.copy() for r in rows]
    bad_rows=[]
    for index in range(40):
        bad=rows[0].copy(); bad["facility_id"]=f"BAD-{index:03d}"; bad["completeness_pct"]="bad"; bad_rows.append(bad)
    summary=summary_for(rows+[rows[0].copy()]+bad_rows,tmp_path)
    report=DataQualityObservatory().assess(rows,summary,default_lineage()[:-1],"anomaly-001")
    rule_ids={f["rule_id"] for f in report["findings"]}
    assert {"DQ-VAL-001","DQ-UNQ-001","DQ-LIN-001","DQ-ANOM-001"}.issubset(rule_ids)
    assert rows==original

def test_human_review_is_required_and_single_transition():
    service=DataQualityObservatory(); rows=generate_rows(12)
    report=service.assess(rows,{"input_rows":len(rows),"accepted_rows":len(rows)-1,"rejected_rows":1,"duplicate_rows":0},default_lineage()[:-1],"review-001")
    finding=report["findings"][0]
    reviewed=service.review_finding(finding["finding_id"],"reviewer-1","accepted","Reviewed synthetic evidence")
    assert reviewed["status"]=="accepted" and reviewed["reviewer_id"]=="reviewer-1"
    with pytest.raises(ObservatoryError,match="already closed"): service.review_finding(finding["finding_id"],"reviewer-1","accepted","again")

def test_invalid_summary_and_empty_rows_fail_closed():
    service=DataQualityObservatory()
    with pytest.raises(ObservatoryError,match="inconsistent"): service.assess(generate_rows(12),{"input_rows":10,"accepted_rows":10,"rejected_rows":2,"duplicate_rows":0},default_lineage(),"bad")
    with pytest.raises(ObservatoryError,match="at least one"): service.assess([],{"input_rows":0,"accepted_rows":0,"rejected_rows":0,"duplicate_rows":0},[],"empty")

def test_api_health_assessment_findings_review_and_strict_schema(tmp_path):
    client=TestClient(create_app()); rows=generate_rows(12); summary=summary_for(rows,tmp_path)
    assert client.get("/health/live").json()["live_dhis2_connection"] is False
    response=client.post("/v1/assess",json={"batch_id":"api-001","rows":rows,"etl_summary":summary,"lineage_events":default_lineage(),"extra":True})
    assert response.status_code==422
    response=client.post("/v1/assess",json={"batch_id":"api-001","rows":rows,"etl_summary":summary,"lineage_events":default_lineage()})
    assert response.status_code==201 and response.json()["finding_count"]==0
    assert client.get("/v1/findings").json()==[]
    assert len(client.get("/v1/rules").json()["rules"])==6
