import json
from pathlib import Path
from .assessment import assess
def main():
 r=assess([{"name":"mobile-sync","source":"offline Android app","destination":"API gateway","data_classification":"sensitive","purpose":"synthetic workflow synchronization"},{"name":"analytics","source":"curated aggregate store","destination":"dashboard","data_classification":"internal","purpose":"synthetic programme monitoring"}])
 p=Path("project_30_privacy_threat_model/output");p.mkdir(parents=True,exist_ok=True);(p/"privacy-threat-assessment.json").write_text(json.dumps(r,indent=2)+"\n");print({"flows":len(r["data_flows"]),"threats":len(r["threats"])})
if __name__=="__main__":main()
