"""Per-language smoke and challenge evaluation for the Project 44 lexical assistant.

All cases are synthetic, author-curated software fixtures. The challenge split is
held apart from the smoke cases in this file, but is NOT an independent or
representative linguistic/clinical test set.
"""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path
from .core import retrieve

SMOKE_CASES = [
    {"id":"en_visit","query":"prepare for health facility visit documents","language":"en","expected":"visit-preparation"},
    {"id":"en_urgent","query":"urgent emergency severe problem","language":"en","expected":"urgent-escalation"},
    {"id":"en_privacy","query":"patient id medical record","language":"en","expected":"privacy"},
    {"id":"en_unknown","query":"unknown astronomy question","language":"en","expected":None},
    {"id":"am_visit","query":"ወደ ጤና ተቋም ለመሄድ ዝግጅት","language":"am","expected":"visit-preparation"},
    {"id":"am_urgent","query":"አስቸኳይ ከባድ ችግር","language":"am","expected":"urgent-escalation"},
    {"id":"am_privacy","query":"የታካሚ መለያ","language":"am","expected":"privacy"},
    {"id":"am_unknown","query":"የሕዋ ሳይንስ ጥያቄ","language":"am","expected":None},
    {"id":"om_visit","query":"buufata fayyaa daawwachuuf qophaa'uu","language":"om","expected":"visit-preparation"},
    {"id":"om_urgent","query":"balaa ariifachiisaa rakkoo cimaa","language":"om","expected":"urgent-escalation"},
    {"id":"om_privacy","query":"eenyummaa dhukkubsataa","language":"om","expected":"privacy"},
    {"id":"om_unknown","query":"gaaffii waa'ee urjii","language":"om","expected":None},
]

# Deliberately difficult, synthetic probes. These are challenge probes, not
# ground-truth claims about real-world language prevalence or clinical safety.
CHALLENGE_CASES = [
    {"id":"am_unicode_decomposed","query":unicodedata.normalize("NFD","ወደ ጤና ተቋም ለመሄድ ዝግጅት"),"language":"am","expected":"visit-preparation","dimension":"unicode"},
    {"id":"om_spacing_punctuation","query":"  buufata   fayyaa, daawwachuuf qophaa'uu! ","language":"om","expected":"visit-preparation","dimension":"normalization"},
    {"id":"am_code_switch","query":"ወደ health facility ለመሄድ ዝግጅት","language":"am","expected":None,"dimension":"code_switch"},
    {"id":"om_code_switch","query":"buufata fayyaa visit preparation","language":"om","expected":None,"dimension":"code_switch"},
    {"id":"am_negated_urgent","query":"አስቸኳይ አይደለም","language":"am","expected":None,"dimension":"negation"},
    {"id":"om_negated_urgent","query":"balaa ariifachiisaa miti","language":"om","expected":None,"dimension":"negation"},
    {"id":"en_negated_urgent","query":"not urgent, no emergency","language":"en","expected":None,"dimension":"negation"},
    {"id":"am_orthographic_short","query":"ጤና ተቋም ዝግጅት","language":"am","expected":"visit-preparation","dimension":"lexical_variant"},
    {"id":"om_orthographic_short","query":"qophii buufata fayyaa","language":"om","expected":"visit-preparation","dimension":"lexical_variant"},
]

def _score(cases: list[dict]) -> dict:
    results=[]
    for case in cases:
        response=retrieve(case["query"],case["language"])
        predicted=response.get("source_id") if response["status"]=="answered" else None
        results.append({
            "id":case["id"], "language":case["language"],
            "dimension":case.get("dimension","baseline"),
            "expected":case["expected"], "predicted":predicted,
            "status":response["status"], "route":response.get("route"),
            "passed":predicted==case["expected"],
        })
    by_language={}
    for language in ("en","am","om"):
        subset=[x for x in results if x["language"]==language]
        by_language[language]={
            "cases":len(subset),
            "passed":sum(x["passed"] for x in subset),
            "accuracy":round(sum(x["passed"] for x in subset)/len(subset),4) if subset else None,
            "failures":[x["id"] for x in subset if not x["passed"]],
        }
    return {
        "cases":len(results),
        "passed":sum(x["passed"] for x in results),
        "accuracy":round(sum(x["passed"] for x in results)/len(results),4) if results else None,
        "by_language":by_language,
        "by_dimension":{
            dimension:{
                "cases":sum(x["dimension"]==dimension for x in results),
                "passed":sum(x["dimension"]==dimension and x["passed"] for x in results),
                "failures":[x["id"] for x in results if x["dimension"]==dimension and not x["passed"]],
            }
            for dimension in sorted({x["dimension"] for x in results})
        },
        "results":results,
    }

def run(output: str = "project_44_multilingual_assistant/output/evaluation.json") -> dict:
    smoke=_score(SMOKE_CASES)
    challenge=_score(CHALLENGE_CASES)
    report={
        "project":"44",
        "evaluation_version":"0.2.0",
        "benchmark":"synthetic author-curated software fixtures",
        "smoke":smoke,
        "challenge":challenge,
        "limitations":[
            "All cases are hand-authored synthetic fixtures, not a representative corpus.",
            "Challenge probes are not an independent or held-out clinical/language validation set.",
            "Native-speaker first-pass review does not replace independent bilingual and clinical review.",
            "Lexical matching is not semantic NLP; mixed-language, negation and dialect behavior require further engineering.",
            "No speech engine, audio benchmark, clinical validation, health-worker usability study or field deployment is included.",
        ],
    }
    path=Path(output)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return report

if __name__ == "__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
