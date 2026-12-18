"""ASR metadata validation and corpus-level WER/CER; no audio model runs in CI."""
from __future__ import annotations
from collections import defaultdict
import re
import unicodedata

SUPPORTED_LANGUAGES={"am","om","ti"}

def _distance(a:list,b:list)->int:
    previous=list(range(len(b)+1))
    for i,left in enumerate(a,1):
        current=[i]
        for j,right in enumerate(b,1):
            current.append(min(current[-1]+1,previous[j]+1,previous[j-1]+(left!=right)))
        previous=current
    return previous[-1]

def normalize_text(value:str)->str:
    return " ".join(unicodedata.normalize("NFC",value).strip().split())

def word_error_counts(reference:str,hypothesis:str)->tuple[int,int]:
    ref=normalize_text(reference).split()
    hyp=normalize_text(hypothesis).split()
    return _distance(ref,hyp),len(ref)

def character_error_counts(reference:str,hypothesis:str)->tuple[int,int]:
    ref=list(normalize_text(reference))
    hyp=list(normalize_text(hypothesis))
    return _distance(ref,hyp),len(ref)

def _ratio(errors:int,reference_units:int)->float:
    if reference_units==0:return 0.0 if errors==0 else 1.0
    return errors/reference_units

def word_error_rate(reference:str,hypothesis:str)->float:
    errors,units=word_error_counts(reference,hypothesis)
    return _ratio(errors,units)

def character_error_rate(reference:str,hypothesis:str)->float:
    errors,units=character_error_counts(reference,hypothesis)
    return _ratio(errors,units)

def validate_audio_manifest_record(record:dict)->list[str]:
    errors=[]
    if not record.get("record_id"):errors.append("record_id is required")
    if record.get("language") not in SUPPORTED_LANGUAGES:errors.append("language must be am, om or ti")
    if record.get("consent_status")!="approved":errors.append("audio consent/licence must be approved")
    digest=record.get("audio_sha256","")
    if not re.fullmatch(r"[0-9a-f]{64}",digest):errors.append("audio_sha256 must be a lowercase SHA-256 digest")
    duration=record.get("duration_seconds")
    if not isinstance(duration,(int,float)) or duration<=0 or duration>3600:errors.append("duration_seconds must be greater than 0 and at most 3600")
    if record.get("sample_rate_hz") not in {8000,16000,22050,24000,44100,48000}:errors.append("unsupported sample_rate_hz")
    if record.get("channels") not in {1,2}:errors.append("channels must be 1 or 2")
    if not record.get("speaker_id"):errors.append("speaker_id is required for speaker-disjoint evaluation")
    return errors

def score_transcripts(cases:list[dict])->dict:
    buckets=defaultdict(list)
    for case in cases:
        language=case.get("language")
        if language not in SUPPORTED_LANGUAGES:raise ValueError(f"unsupported language: {language}")
        if "reference" not in case or "hypothesis" not in case:raise ValueError("reference/hypothesis pair is required")
        if not isinstance(case["reference"],str) or not isinstance(case["hypothesis"],str):
            raise ValueError("reference and hypothesis must be strings")
        buckets[language].append(case)
    result={}
    for language,rows in sorted(buckets.items()):
        w_errors=w_units=c_errors=c_units=0
        for row in rows:
            e,u=word_error_counts(row["reference"],row["hypothesis"]);w_errors+=e;w_units+=u
            e,u=character_error_counts(row["reference"],row["hypothesis"]);c_errors+=e;c_units+=u
        result[language]={
            "utterances":len(rows),
            "wer":round(_ratio(w_errors,w_units),6),
            "cer":round(_ratio(c_errors,c_units),6),
            "macro_utterance_wer":round(sum(word_error_rate(x["reference"],x["hypothesis"]) for x in rows)/len(rows),6),
            "reference_words":w_units,"word_edits":w_errors,
            "reference_characters":c_units,"character_edits":c_errors,
            "aggregation":"corpus_micro; macro_utterance_wer also reported"
        }
    return {"languages":result,"total_utterances":sum(len(v) for v in buckets.values()),
      "evaluation_scope":"transcript text only; not an audio-model benchmark"}
