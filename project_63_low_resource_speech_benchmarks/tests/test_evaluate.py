import pytest
from project_63_low_resource_speech_benchmarks.evaluate import evaluate_slices

def test_reports_language_dialect_and_condition_slices():
    cases=[{"language":"am","dialect":"d1","condition":"clean","reference":"abc","hypothesis":"abc","data_status":"synthetic"},
      {"language":"am","dialect":"d2","condition":"noise","reference":"abc","hypothesis":"abd","data_status":"synthetic"}]
    result=evaluate_slices(cases)
    assert len(result["slices"])==2
    assert result["benchmark_status"]=="synthetic_text_fixture"
    assert result["audio_model_evaluated"] is False

def test_requires_language_slice_metadata_and_nonempty_suite():
    with pytest.raises(ValueError):evaluate_slices([])
    with pytest.raises(ValueError):evaluate_slices([{"language":"am"}])
