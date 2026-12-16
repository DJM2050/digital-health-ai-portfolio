"""Reproducible synthetic benchmark runner for ASR and TTS metadata."""
from __future__ import annotations
import json
from pathlib import Path
from .metrics import asr_metrics,summarize_asr,tts_metrics

CASES=[
 {"id":"en-001","language":"en","reference":"Please prepare for your health facility visit","hypothesis":"Please prepare for your health facility visit"},
 {"id":"en-002","language":"en","reference":"Wash your hands with clean water","hypothesis":"Wash your hands with water"},
 {"id":"am-001","language":"am","reference":"ወደ ጤና ተቋም ለመሄድ ይዘጋጁ","hypothesis":"ወደ ጤና ተቋም ለመሄድ ይዘጋጁ"},
 {"id":"am-002","language":"am","reference":"እባክዎ እጅዎን በንጹህ ውሃ ይታጠቡ","hypothesis":"እባክዎ እጅዎን በውሃ ይታጠቡ"},
 {"id":"om-001","language":"om","reference":"Gara buufata fayyaa deemuu qophaa'i","hypothesis":"Gara buufata fayyaa deemuu qophaa'i"},
 {"id":"om-002","language":"om","reference":"Maaloo harka kee bishaan qulqulluun dhiqadhu","hypothesis":"Maaloo harka kee bishaaniin dhiqadhu"}
]
TTS=[
 {"id":"tts-en-001","language":"en","status":"success","latency_ms":420,"audio_duration_ms":3100,"human_intelligibility_score":4},
 {"id":"tts-am-001","language":"am","status":"success","latency_ms":710,"audio_duration_ms":2800,"human_intelligibility_score":3},
 {"id":"tts-om-001","language":"om","status":"failed","latency_ms":None,"audio_duration_ms":None,"human_intelligibility_score":None}
]
def run(output="project_11_speech_accessibility/output/benchmark.json"):
 rows=[{"case_id":c["id"],**asr_metrics(c["reference"],c["hypothesis"],c["language"])} for c in CASES]
 report={"project":"11","benchmark_type":"synthetic transcript-pair and TTS metadata harness","data_mode":"synthetic","asr":{"summary":summarize_asr(rows),"cases":rows},"tts":tts_metrics(TTS),"tts_cases":TTS,"interpretation":["ASR scores are computed from hand-authored reference/hypothesis text pairs; no audio is decoded and no ASR model is run.","TTS results are synthetic metadata fixtures; no speech waveform is generated or listened to by this runner.","WER and CER can be misleading for morphologically rich or agglutinative languages; publish tokenization and normalization rules with every language benchmark.","Amharic and Afaan Oromoo fixtures require qualified native-speaker review before any external evaluation.","Do not compare model vendors or claim language performance from this tiny synthetic set."]}
 path=Path(output); path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 return report
if __name__=="__main__": print(json.dumps(run(),ensure_ascii=False,indent=2))
