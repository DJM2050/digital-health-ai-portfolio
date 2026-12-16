import pytest
from project_11_speech_accessibility.metrics import normalize,asr_metrics,summarize_asr,tts_metrics
from project_11_speech_accessibility.benchmark import run

def test_unicode_normalization_preserves_ethiopic_and_casefolds():
 assert normalize("  የጤና፣ ተቋም! ","am")=="የጤና ተቋም"
 assert normalize("GARA BUUFATA FAYYAA.","om")=="gara buufata fayyaa"

def test_asr_metrics_exact_and_error_case():
 exact=asr_metrics("Hello, world!","hello world","en")
 assert exact["exact_match"] and exact["wer"]==0 and exact["cer"]==0
 error=asr_metrics("wash your hands","wash hands","en")
 assert error["word_edits"]==1 and error["wer"]==pytest.approx(1/3)

def test_metrics_are_separated_by_language():
 rows=[asr_metrics("a b","a b","en"),asr_metrics("a b","a","en"),asr_metrics("ሀ ለ","ሀ ለ","am")]
 result=summarize_asr(rows)
 assert result["samples"]==3 and result["by_language"]["en"]["samples"]==2 and result["by_language"]["am"]["mean_wer"]==0

def test_rejects_unknown_language_and_empty_summary():
 with pytest.raises(ValueError): normalize("text","xx")
 with pytest.raises(ValueError): summarize_asr([])

def test_tts_metrics_report_success_latency_and_human_rating_caveat():
 result=tts_metrics([{"status":"success","latency_ms":100,"human_intelligibility_score":4},{"status":"failed","latency_ms":None}])
 assert result["success_rate"]==0.5 and result["mean_latency_ms"]==100 and result["mean_human_intelligibility"]==4
 assert "not MOS" in result["warning"]

def test_tts_rejects_invalid_latency_and_rating():
 with pytest.raises(ValueError): tts_metrics([{"status":"success","latency_ms":-1}])
 with pytest.raises(ValueError): tts_metrics([{"status":"success","latency_ms":1,"human_intelligibility_score":6}])

def test_benchmark_writes_reproducible_report(tmp_path):
 report=run(str(tmp_path/"report.json"))
 assert report["asr"]["summary"]["samples"]==6
 assert report["tts"]["samples"]==3
 assert (tmp_path/"report.json").exists()
