import pytest
from project_33_qa_field_simulation.simulator import SCENARIOS,build_report,run_scenario
def test_all_field_contract_scenarios_pass():
 r=build_report();assert r["scenarios"]==5 and r["passed"]==5
def test_unknown_scenario_rejected():
 with pytest.raises(ValueError):run_scenario({"id":"unknown","events":[],"expected":[]})
def test_conflict_scenario_preserves_no_overwrite_invariant():
 r=run_scenario(next(x for x in SCENARIOS if x["id"]=="conflict"))
 assert "no_silent_overwrite" in r["asserted_invariants"]
