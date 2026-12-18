import pytest
from project_53_ethiopian_asr_finetune.speech import (
    character_error_rate,score_transcripts,validate_audio_manifest_record,word_error_rate)

def test_exact_and_error_rate_metrics():
    assert word_error_rate("akkam jirtu","akkam jirtu")==0
    assert word_error_rate("akkam jirtu","akkam jirta")==0.5
    assert character_error_rate("abc","abc")==0

def test_audio_manifest_requires_permission_and_speaker_identity():
    record={"record_id":"a1","language":"am","consent_status":"pending","audio_sha256":"a"*64,
      "duration_seconds":2.0,"sample_rate_hz":16000,"channels":1}
    errors=validate_audio_manifest_record(record)
    assert any("consent" in e for e in errors)
    assert any("speaker_id" in e for e in errors)

def test_language_metrics_are_separated_and_corpus_weighted():
    report=score_transcripts([
      {"language":"am","reference":"one","hypothesis":"one two"},
      {"language":"am","reference":"a b c d e f g h i","hypothesis":"a b c d e f g h i"},
      {"language":"om","reference":"xyz","hypothesis":"x y"}])
    am=report["languages"]["am"]
    assert am["wer"]==0.1
    assert am["macro_utterance_wer"]==0.5
    assert am["aggregation"].startswith("corpus_micro")
    assert set(report["languages"])=={"am","om"}
    assert report["evaluation_scope"].startswith("transcript text")
    with pytest.raises(ValueError):
        score_transcripts([{"language":"xx","reference":"a","hypothesis":"a"}])
