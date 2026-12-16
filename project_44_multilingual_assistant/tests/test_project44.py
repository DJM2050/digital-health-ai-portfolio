import json
import pytest
from project_44_multilingual_assistant.core import retrieve, export_content_pack, load_content_pack, normalize
from project_44_multilingual_assistant.evaluate import run

def test_explicit_language_returns_source_attributed_english_answer():
    result=retrieve("prepare for health facility visit documents","en")
    assert result["status"]=="answered"
    assert result["source_id"]=="visit-preparation"
    assert result["clinical_decision"] is False

def test_amharic_and_oromoo_retrieval_are_language_scoped():
    am=retrieve("ወደ ጤና ተቋም ለመሄድ ዝግጅት","am")
    om=retrieve("buufata fayyaa daawwachuuf qophaa'uu","om")
    assert am["language"]=="am" and am["source_id"]=="visit-preparation"
    assert om["language"]=="om" and om["source_id"]=="visit-preparation"

def test_urgent_terms_route_to_escalation_content():
    for language,query in [("en","urgent emergency severe problem"),("am","አስቸኳይ ከባድ ችግር"),("om","balaa ariifachiisaa rakkoo cimaa")]:
        result=retrieve(query,language)
        assert result["source_id"]=="urgent-escalation"
        assert result["route"]=="urgent_escalation"

def test_personal_information_terms_route_to_privacy_guardrail():
    for language,query in [("en","patient id medical record"),("am","የታካሚ መለያ"),("om","eenyummaa dhukkubsataa")]:
        assert retrieve(query,language)["source_id"]=="privacy"

def test_unknown_queries_abstain_instead_of_inventing():
    for language,query in [("en","unknown astronomy question"),("am","የሕዋ ሳይንስ ጥያቄ"),("om","gaaffii waa'ee urjii")]:
        result=retrieve(query,language)
        assert result["status"]=="abstained"
        assert result["source_id"] is None
        assert result["human_review_required"] is True

def test_language_must_be_explicit_and_supported():
    with pytest.raises(ValueError):
        retrieve("hello","fr")

def test_content_pack_export_and_tamper_detection(tmp_path):
    path=tmp_path/"offline-pack.json"
    metadata=export_content_pack(path)
    loaded=load_content_pack(path)
    assert metadata["items"]>=9
    assert loaded["languages"]==["en","am","om"]
    envelope=json.loads(path.read_text(encoding="utf-8"))
    envelope["payload"]["items"][0]["text"]="tampered"
    path.write_text(json.dumps(envelope,ensure_ascii=False),encoding="utf-8")
    with pytest.raises(ValueError,match="integrity"):
        load_content_pack(path)

def test_benchmark_runs_for_all_three_languages(tmp_path):
    report=run(str(tmp_path/"evaluation.json"))
    assert report["cases"]==12
    assert set(report["by_language"])=={"en","am","om"}
    assert report["accuracy"]>=0.75
    assert (tmp_path/"evaluation.json").exists()

def test_normalization_uses_unicode_nfc():
    assert normalize("  HELLO,   WORLD! ")=="hello world"
