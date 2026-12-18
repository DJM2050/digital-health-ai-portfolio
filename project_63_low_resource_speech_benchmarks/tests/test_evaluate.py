import pytest
from project_63_low_resource_speech_benchmarks.evaluate import evaluate_slices

def test_reports_language_dialect_and_condition_slices():
    cases=[{"language":"am","dialect":"d1","condition":"clean","reference":"abc","hypothesis":"abc","data_status":"synthetic"},
      {"language":"am","dialect":"d2","condition":"noise","reference":"abc","hypothesis":"abd","data_status":"synthetic"}]
    result=evaluate_slices(cases)
    assert len(result["slices"])==2
    assert result["benchmark_status"]=="synthetic_text_fixture"
    assert result["audio_model_evaluated"] is False

def test_wer_is_micro_aggregated_and_macro_reported():
    result=evaluate_slices([
      {"language":"am","dialect":"d1","condition":"clean","reference":"one","hypothesis":"one two"},
      {"language":"am","dialect":"d1","condition":"clean","reference":"a b c d e f g h i","hypothesis":"a b c d e f g h i"}])
    row=result["slices"][0]
    assert row["wer"]==0.1
    assert row["macro_utterance_wer"]==0.5

def test_requires_language_slice_metadata_and_nonempty_suite():
    with pytest.raises(ValueError):evaluate_slices([])
    with pytest.raises(ValueError):evaluate_slices([{"language":"am"}])



def test_empty_reference_and_malformed_metadata_are_rejected():
    with pytest.raises(ValueError, match="reference must contain"):
        evaluate_slices([{
            "language": "am", "dialect": "unspecified", "condition": "clean",
            "reference": "   ", "hypothesis": "some words",
        }])
    with pytest.raises(ValueError, match="must be an object"):
        evaluate_slices(["not-a-case"])
    with pytest.raises(ValueError, match="must be non-empty"):
        evaluate_slices([{
            "language": "am", "dialect": " ", "condition": "clean",
            "reference": "valid reference", "hypothesis": "",
        }])


def test_macro_cer_and_character_counts_are_reported():
    result = evaluate_slices([{
        "language": "om", "dialect": "standard", "condition": "clean",
        "reference": "akkam", "hypothesis": "akkam",
        "data_status": "synthetic",
    }])
    row = result["slices"][0]
    assert row["cer"] == 0
    assert row["macro_utterance_cer"] == 0
    assert row["reference_characters"] == 5
    assert row["character_edits"] == 0


def test_unsupported_language_and_blank_condition_are_rejected():
    base = {
        "language": "xx", "dialect": "standard", "condition": "clean",
        "reference": "reference", "hypothesis": "hypothesis",
    }
    with pytest.raises(ValueError, match="unsupported language"):
        evaluate_slices([base])
    with pytest.raises(ValueError, match="dialect and condition"):
        evaluate_slices([{**base, "language": "am", "condition": " "}])
