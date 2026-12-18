"""Synthetic cross-project smoke suite for the Projects 52–64 engineering track.

This composes stable provider/contracts without downloading weights, using
patient data, contacting government endpoints or performing clinical validation.
"""
from __future__ import annotations
import asyncio
import importlib
import json
from pathlib import Path
import pkgutil
import tempfile

from project_53_ethiopian_asr_finetune.speech import score_transcripts
from project_54_ethiopian_tts_finetune.tts import SynthesisRequest,validate_request
from project_55_ambient_voice_to_voice_health.pipeline import run_turn
from project_58_model_deploy_ops.deployment import deployment_gate,verify_local_artifact,sha256_file
from project_59_hep_assist_api_orchestration.api import create_app
from project_60_medical_terminology_normalizer.normalizer import TerminologyNormalizer
from project_61_sovereign_ai_eaii_moh.bundle import build_bundle,verify_bundle
from project_61_sovereign_ai_eaii_moh.installer import install_bundle
from project_61_sovereign_ai_eaii_moh.readiness import evaluate_readiness
from project_62_safety_guardrails_clinical_qa.guardrails import assess_request,assess_response
from project_63_low_resource_speech_benchmarks.evaluate import evaluate_slices
from project_64_echis_integration.contract import CONTRACT_VERSION,SQLiteEventStore
from project_64_echis_integration.project17_bridge import validate_against_project17

class _ASR:
    async def transcribe(self,audio_chunks,language):return "summarize approved public health guidance"
class _Text:
    async def generate(self,text,evidence_ids):
        return {"text":"General information from the approved source.","citation_ids":evidence_ids}
class _TTS:
    async def synthesize(self,text,language):
        yield b"synthetic-audio-frame"

def _package_inventory(package_name:str)->dict:
    package=importlib.import_module(package_name)
    modules=sorted(item.name for item in pkgutil.iter_modules(package.__path__))
    return {"package_loaded":True,"modules_discovered":len(modules)}

def run_cross_project_smoke()->dict:
    results={}
    # Package/experiment boundaries for 52 and 56 are loaded without training
    # or assuming a particular model architecture or local dataset availability.
    importlib.import_module("project_52_clinical_llm_finetune.experiment")
    results["52_model_experiment"]={"module_loaded":True,"training_executed":False}
    results["56_data_pipeline"]=_package_inventory("project_56_health_ml_data_pipeline")

    # 53/63: language-aware transcript metrics and slice-based reporting.
    transcripts=score_transcripts([
      {"language":"am","reference":"ሰላም እንዴት","hypothesis":"ሰላም እንዴት"},
      {"language":"om","reference":"akkam jirtu","hypothesis":"akkam jirta"}])
    slices=evaluate_slices([
      {"language":"am","dialect":"unspecified","condition":"synthetic-clean",
       "reference":"ሰላም","hypothesis":"ሰላም","data_status":"synthetic"},
      {"language":"om","dialect":"unspecified","condition":"synthetic-clean",
       "reference":"akkam","hypothesis":"akkam","data_status":"synthetic"}])
    results["53_asr_text_metrics"]={"languages":sorted(transcripts["languages"]),
      "audio_model_evaluated":False}
    results["63_speech_slices"]={"slices":len(slices["slices"]),"audio_model_evaluated":False}

    # 54/62/55: consent and request+response safety before speech output.
    request=SynthesisRequest("ሰላም","am")
    assert validate_request(request)==[]
    assert assess_request("summarize approved public guidance",["approved-source"])["action"]=="allow_limited"
    assert assess_response("General information",["approved-source"],["approved-source"])["action"]=="allow_limited"
    async def voice():
        return [event async for event in run_turn([b"synthetic-audio"],"am",True,
            _ASR(),_Text(),_TTS(),["approved-source"])]
    voice_events=asyncio.run(voice())
    assert any(event.event=="audio_frame" for event in voice_events)
    results["54_tts_request"]={"valid":True,"audio_generated":False}
    results["62_safety"]={"policy_checks_passed":True,"clinical_validation":False}
    results["55_voice_orchestration"]={"events":[event.event for event in voice_events],
      "full_duplex_streaming":False}

    # 57: evaluation harness package is loaded; clinical references are not inferred.
    results["57_evaluation_harness"]=_package_inventory("project_57_clinical_eval_harness")

    # 58: verify a local artifact and the technical readiness gate.
    with tempfile.TemporaryDirectory() as directory:
        model=Path(directory)/"model-fixture.bin";model.write_bytes(b"synthetic-model-artifact")
        artifact=verify_local_artifact(directory,"model-fixture.bin",sha256_file(model))
        gate=deployment_gate({key:True for key in (
          "artifact_verified","image_scanned","model_license_approved","access_controlled",
          "telemetry_configured","rollback_tested")})
    assert artifact["ready"] and gate["ready_for_deployment"]
    results["58_artifact_and_gate"]={"checksum_verified":artifact["ready"],
      "technical_controls_complete":gate["ready_for_deployment"],"production_validation":"not_performed"}

    # 59: API is exercised with injected synthetic dependencies and a demo role.
    class Retriever:
        def retrieve(self,question,language):
            return [{"source_id":"smoke-source","text":"Approved synthetic public information"}]
    class Model:
        def generate(self,question,documents,language):
            return {"text":"General information from the approved source.","citation_ids":["smoke-source"]}
    from fastapi.testclient import TestClient
    api=TestClient(create_app(Retriever(),Model(),token_roles_config={"smoke-token":"frontline_worker"}))
    response=api.post("/v1/assist",headers={"Authorization":"Bearer smoke-token"},
      json={"request_id":"cross-project-smoke-001","question":"summarize approved guidance","language":"en"})
    assert response.status_code==200 and response.json()["status"]=="answered"
    results["59_application_api"]={"status":response.json()["status"],
      "clinical_decision_support":response.json()["clinical_decision_support"]}

    # 60: human-reviewed alias normalization; no official clinical vocabulary asserted.
    normalizer=TerminologyNormalizer([{"alias":"synthetic local phrase","concept_id":"SYN-001",
      "display":"Synthetic concept","mapping_version":"0.1","source_reference":"synthetic-fixture",
      "approval_status":"approved"}])
    normalized=normalizer.resolve(" synthetic local phrase ")
    assert normalized["outcome"]=="exact"
    results["60_terminology"]={"resolution":normalized["outcome"],"official_terminology":False}

    # 61: air-gap package lifecycle: build, verify, install into an empty folder.
    with tempfile.TemporaryDirectory() as directory:
        root=Path(directory)/"source";root.mkdir()
        (root/"RUNBOOK.md").write_text("Synthetic deployment runbook",encoding="utf-8")
        manifest_path=Path(directory)/"manifest.json"
        manifest_path.write_text(json.dumps({"schema":"sovereign-ai-bundle.v1","bundle_id":"smoke-bundle",
          "files":[{"source":"RUNBOOK.md","destination":"RUNBOOK.md",
            "data_classification":"documentation","licence_status":"original","purpose":"synthetic smoke"}]}))
        archive=Path(directory)/"bundle.tar.gz"
        build_bundle(str(root),str(manifest_path),str(archive))
        verified=verify_bundle(str(archive))
        installed=install_bundle(str(archive),str(Path(directory)/"installed"))
        assert verified["valid"] and installed["installed"]
    readiness=evaluate_readiness({})
    results["61_sovereign_bundle"]={"verified":verified["valid"],
      "installed_files":installed["installed_files"],
      "authorized_deployment_ready":readiness["ready_for_authorized_deployment"]}

    # 64 -> 17: durable local event store and reuse of Project 17 mock contract.
    event={"event_id":"smoke-event-001","contract_version":CONTRACT_VERSION,
      "event_type":"household_visit","occurred_at":"2026-01-01T10:00:00Z",
      "source_system":"synthetic-smoke","idempotency_key":"smoke-key-001",
      "data":{"synthetic":True,"facility_code":"SYN-FAC-001"}}
    store=SQLiteEventStore(":memory:")
    first=store.ingest(event);replay=store.ingest(event)
    bridge=validate_against_project17(event)
    assert first["status"]=="accepted" and replay["status"]=="replayed" and bridge["status"]=="valid"
    store.close()
    results["64_echis_to_17_contract"]={"first":first["status"],"replay":replay["status"],
      "project17_validation":bridge["status"],"official_echis_contract":False}

    projects=[str(number) for number in range(52,65)]
    return {"suite":"projects-52-64-synthetic-integration","projects_covered":projects,
      "all_smoke_checks_passed":True,"results":results,
      "not_executed":["LLM/ASR/TTS model training","real audio transcription/synthesis",
        "GPU serving/load tests","clinical validation","government or health-system integration"],
      "data_scope":"synthetic fixtures only"}

def main():
    report=run_cross_project_smoke()
    output=Path("project_57_clinical_eval_harness/output")
    output.mkdir(parents=True,exist_ok=True)
    (output/"projects-52-64-integration.json").write_text(
      json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"all_smoke_checks_passed":report["all_smoke_checks_passed"],
      "projects_covered":report["projects_covered"]},ensure_ascii=False))
if __name__=="__main__":main()
