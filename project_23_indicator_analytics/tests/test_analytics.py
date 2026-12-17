import copy,pytest
from project_23_indicator_analytics.analytics import DEFINITIONS,IndicatorError,calculate_scorecard,validate_definition
from project_23_indicator_analytics.benchmark import build_report,synthetic_records
def test_benchmark_reproducible_and_exclusions():
 a,b=build_report(),build_report()
 assert a["reproducibility"]==b["reproducibility"]
 assert a["cohort"]["eligible_members"]==48
 assert a["cohort"]["exclusions"]["duplicate_person_period"]==1
 assert a["cohort"]["exclusions"]["outside_cohort_window"]==1
def test_ratio_of_sums():
 rows=[{"person_key":f"a{i}","region":"A","facility":"Large","index_date":"2026-01-01","followup_date":"2026-01-05" if i<9 else None,"followup_status":"completed" if i<9 else "not_completed"} for i in range(10)]
 rows.append({"person_key":"b","region":"B","facility":"Small","index_date":"2026-01-01","followup_date":None,"followup_status":"not_completed"})
 r=calculate_scorecard(rows,"synthetic_followup_completion","2026-01-01","2026-01-31",suppression_threshold=1)
 assert (r["overall"]["numerator"],r["overall"]["denominator"],r["overall"]["value"])==(9,11,81.82)
def test_suppression_withholds_all_counts():
 r=calculate_scorecard(synthetic_records()[:3],"synthetic_followup_completion","2026-01-01","2026-01-31")
 assert r["overall"]["suppressed"] and r["overall"]["numerator"] is None
 assert all(x["suppressed"] and x["denominator"] is None for x in r["disaggregation"]["rows"])
def test_unknown_and_unapproved_definitions_rejected():
 with pytest.raises(IndicatorError): validate_definition("missing")
 altered=copy.deepcopy(DEFINITIONS); altered["draft"]={**altered["synthetic_followup_completion"],"approved":False}
 with pytest.raises(IndicatorError): validate_definition("draft",altered)
def test_invalid_period_and_aggregation_rejected():
 with pytest.raises(IndicatorError): calculate_scorecard(synthetic_records(),"synthetic_followup_completion","2026-02-01","2026-01-01")
 altered=copy.deepcopy(DEFINITIONS); altered["bad"]={**altered["synthetic_followup_completion"],"aggregation":"mean_of_rates"}
 with pytest.raises(IndicatorError): validate_definition("bad",altered)
def test_followup_outside_window_not_success():
 rows=[{"person_key":"x","region":"R","facility":"F","index_date":"2026-01-01","followup_date":"2026-03-01","followup_status":"completed"}]
 r=calculate_scorecard(rows,"synthetic_followup_completion","2026-01-01","2026-01-31",suppression_threshold=1)
 assert r["overall"]["numerator"]==0 and r["overall"]["value"]==0
