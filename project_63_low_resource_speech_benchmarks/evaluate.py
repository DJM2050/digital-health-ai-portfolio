"""Slice-aware transcript benchmark reporting for low-resource languages."""
from __future__ import annotations
from collections import defaultdict
from project_53_ethiopian_asr_finetune.speech import word_error_rate,character_error_rate

def evaluate_slices(cases:list[dict])->dict:
    if not cases:raise ValueError("benchmark cases are required")
    groups=defaultdict(list)
    for i,row in enumerate(cases):
        for key in ("language","dialect","condition","reference","hypothesis"):
            if key not in row:raise ValueError(f"case[{i}] missing {key}")
        groups[(row["language"],row["dialect"],row["condition"])].append(row)
    slices=[]
    for (language,dialect,condition),rows in sorted(groups.items()):
        if language not in {"am","om","ti"}:raise ValueError(f"unsupported language: {language}")
        slices.append({"language":language,"dialect":dialect,"condition":condition,"utterances":len(rows),
          "wer":round(sum(word_error_rate(x["reference"],x["hypothesis"]) for x in rows)/len(rows),6),
          "cer":round(sum(character_error_rate(x["reference"],x["hypothesis"]) for x in rows)/len(rows),6)})
    return {"slices":slices,"utterances":len(cases),
      "benchmark_status":"synthetic_text_fixture" if all(x.get("data_status")=="synthetic" for x in cases) else "user_supplied_text_requires_provenance_review",
      "audio_model_evaluated":False,"research_publication":False}
