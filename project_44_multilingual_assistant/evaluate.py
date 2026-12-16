"""Small deterministic retrieval and abstention benchmark for the bundled demo pack."""
from __future__ import annotations
import json
from pathlib import Path
from .core import retrieve

CASES = [
    {"query":"prepare for health facility visit documents","language":"en","expected":"visit-preparation"},
    {"query":"urgent emergency severe problem","language":"en","expected":"urgent-escalation"},
    {"query":"patient id medical record","language":"en","expected":"privacy"},
    {"query":"unknown astronomy question","language":"en","expected":None},
    {"query":"ወደ ጤና ተቋም ለመሄድ ዝግጅት","language":"am","expected":"visit-preparation"},
    {"query":"አስቸኳይ ከባድ ችግር","language":"am","expected":"urgent-escalation"},
    {"query":"የታካሚ መለያ","language":"am","expected":"privacy"},
    {"query":"የሕዋ ሳይንስ ጥያቄ","language":"am","expected":None},
    {"query":"buufata fayyaa daawwachuuf qophaa'uu","language":"om","expected":"visit-preparation"},
    {"query":"balaa ariifachiisaa rakkoo cimaa","language":"om","expected":"urgent-escalation"},
    {"query":"eenyummaa dhukkubsataa","language":"om","expected":"privacy"},
    {"query":"gaaffii waa'ee urjii","language":"om","expected":None},
]

def run(output: str = "project_44_multilingual_assistant/output/evaluation.json") -> dict:
    results=[]
    correct=0
    for case in CASES:
        response=retrieve(case["query"],case["language"])
        predicted=response.get("source_id") if response["status"]=="answered" else None
        passed=predicted==case["expected"]
        correct+=int(passed)
        results.append({"language":case["language"],"expected":case["expected"],"predicted":predicted,"status":response["status"],"passed":passed})
    report={"project":"44","benchmark":"synthetic curated query set","cases":len(CASES),"correct":correct,"accuracy":correct/len(CASES),"by_language":{lang:{"cases":sum(x["language"]==lang for x in results),"correct":sum(x["language"]==lang and x["passed"] for x in results)} for lang in ("en","am","om")},"results":results,"limitations":["Small hand-authored benchmark; not a representative user study.","Amharic and Afaan Oromoo translations require qualified local review.","No speech recognition, generative LLM, clinical validation or field evaluation."]}
    path=Path(output); path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return report

if __name__ == "__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
