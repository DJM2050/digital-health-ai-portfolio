"""Transparent ASR/TTS benchmark metrics; no model inference is performed."""
from __future__ import annotations
import unicodedata

def normalize(text: str, language: str) -> str:
    if language not in {"en","am","om"}: raise ValueError("unsupported language")
    value=unicodedata.normalize("NFC",text).casefold().strip()
    # Preserve Ethiopic script and Oromo apostrophes; remove punctuation without
    # transliterating or deleting script-specific characters.
    chars=[]
    for ch in value:
        category=unicodedata.category(ch)
        if category.startswith("P") or category.startswith("S"):
            chars.append(" ")
        else:
            chars.append(ch)
    return " ".join("".join(chars).split())

def edit_distance(a,b):
    previous=list(range(len(b)+1))
    for i,ca in enumerate(a,1):
        current=[i]
        for j,cb in enumerate(b,1):
            current.append(min(current[-1]+1,previous[j]+1,previous[j-1]+(ca!=cb)))
        previous=current
    return previous[-1]

def asr_metrics(reference: str, hypothesis: str, language: str) -> dict:
    ref=normalize(reference,language); hyp=normalize(hypothesis,language)
    rw=ref.split(); hw=hyp.split()
    word_errors=edit_distance(rw,hw)
    char_errors=edit_distance(list(ref.replace(" ","")),list(hyp.replace(" ","")))
    return {
      "language":language,"reference_tokens":len(rw),"hypothesis_tokens":len(hw),
      "word_edits":word_errors,"wer":word_errors/max(1,len(rw)),
      "character_edits":char_errors,"cer":char_errors/max(1,len(ref.replace(" ",""))),
      "exact_match":ref==hyp
    }

def summarize_asr(rows):
    if not rows: raise ValueError("at least one ASR row is required")
    languages=sorted({r["language"] for r in rows})
    return {"samples":len(rows),"overall":{"mean_wer":sum(r["wer"] for r in rows)/len(rows),"mean_cer":sum(r["cer"] for r in rows)/len(rows),"exact_match_rate":sum(r["exact_match"] for r in rows)/len(rows)},"by_language":{lang:{"samples":sum(r["language"]==lang for r in rows),"mean_wer":sum(r["wer"] for r in rows if r["language"]==lang)/sum(r["language"]==lang for r in rows),"mean_cer":sum(r["cer"] for r in rows if r["language"]==lang)/sum(r["language"]==lang for r in rows),"exact_match_rate":sum(r["exact_match"] for r in rows if r["language"]==lang)/sum(r["language"]==lang for r in rows)} for lang in languages}}

def tts_metrics(records):
    if not records: raise ValueError("at least one TTS record is required")
    for row in records:
        if row.get("status") not in {"success","failed"}: raise ValueError("TTS status must be success or failed")
        if row["status"]=="success" and (not isinstance(row.get("latency_ms"),(int,float)) or row["latency_ms"]<0): raise ValueError("successful TTS record requires non-negative latency_ms")
        score=row.get("human_intelligibility_score")
        if score is not None and (not isinstance(score,(int,float)) or not 1<=score<=5): raise ValueError("human intelligibility score must be 1..5")
    successful=[r for r in records if r["status"]=="success"]
    rated=[r["human_intelligibility_score"] for r in successful if r.get("human_intelligibility_score") is not None]
    return {"samples":len(records),"success_rate":len(successful)/len(records),"mean_latency_ms":sum(r["latency_ms"] for r in successful)/len(successful) if successful else None,"human_rated_samples":len(rated),"mean_human_intelligibility":sum(rated)/len(rated) if rated else None,"warning":"Human intelligibility ratings are subjective and require a documented, qualified listener protocol; this metric is not MOS unless a formal MOS protocol is used."}
