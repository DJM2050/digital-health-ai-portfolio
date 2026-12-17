import pytest
from project_28_multilingual_speech_pipeline.pipeline import word_error_rate,character_error_rate,SpeechPipeline
def test_error_metrics():
 assert word_error_rate("a b c","a x c")==pytest.approx(1/3)
 assert character_error_rate("abc","abc")==0
def test_missing_engine_fails_closed():
 p=SpeechPipeline()
 assert p.readiness()["audio_processed"] is False
 with pytest.raises(RuntimeError):p.transcribe(b"audio","am")
 with pytest.raises(RuntimeError):p.synthesize("hello","en")
def test_empty_audio_rejected_when_engine_exists():
 class E:
  def transcribe(self,b,l):return "ok"
 with pytest.raises(ValueError):SpeechPipeline(asr=E()).transcribe(b"","am")
