"""Slice-aware transcript benchmark reporting for low-resource languages."""
from __future__ import annotations
from collections import defaultdict
from project_53_ethiopian_asr_finetune.speech import (
    word_error_counts,character_error_counts,word_error_rate,character_error_rate)

def _ratio(errors:int,units:int)->float:
    if units==0:return 0.0 if errors==0 else 1.0
    return errors/units

def evaluate_slices(cases:list[dict])->dict:
    if not cases:raise ValueError("benchmark cases are required")
    groups=defaultdict(list)
    for i,row in enumerate(cases):
        for key in ("language","dialect","condition","reference","hypothesis"):
            if key not in row:raise ValueError(f"case[{i}] missing {key}")
        if not isinstance(row["reference"],str) or not isinstance(row["hypothesis"],str):
            raise ValueError(f"case[{i}] reference/hypothesis must be strings")
        groups[(row["language"],row["dialect"],row["condition"])].append(row)
    slices=[]
    for (language,dialect,condition),rows in sorted(groups.items()):
        if language not in {"am","om","ti"}:raise ValueError(f"unsupported language: {language}")
        we=wu=ce=cu=0
        for row in rows:
            e,u=word_error_counts(row["reference"],row["hypothesis"]);we+=e;wu+=u
            e,u=character_error_counts(row["reference"],row["hypothesis"]);ce+=e;cu+=u
        slices.append({"language":language,"dialect":dialect,"condition":condition,"utterances":len(rows),
          "wer":round(_ratio(we,wu),6),"cer":round(_ratio(ce,cu),6),
          "macro_utterance_wer":round(sum(word_error_rate(x["reference"],x["hypothesis"]) for x in rows)/len(rows),6),
          "reference_words":wu,"word_edits":we,"aggregation":"corpus_micro"})
    return {"slices":slices,"utterances":len(cases),
      "benchmark_status":"synthetic_text_fixture" if all(x.get("data_status")=="synthetic" for x in cases) else "user_supplied_text_requires_provenance_review",
      "audio_model_evaluated":False,"research_publication":False}
