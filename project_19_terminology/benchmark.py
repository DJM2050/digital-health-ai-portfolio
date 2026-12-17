"""Generate synthetic terminology resolution evidence."""
import json
from pathlib import Path
from .service import TerminologyService
def build_report():
 s=TerminologyService()
 exact=s.resolve("SYN-ECHIS","ANC1")
 ambiguous=s.resolve("UNKNOWN","ANC-X","Antenatal first contact")
 unmapped=s.resolve("SYN-NEW","NEW-9","New synthetic concept")
 return {"project":"19","name":"Health Terminology Mapping & Value-Set Service","data_mode":"synthetic-only","official_terminology_service":False,"checks":{"exact_code_resolved":exact["outcome"]=="exact","ambiguous_match_not_auto_selected":ambiguous["outcome"]=="ambiguous" and ambiguous["mapping"] is None,"unmapped_queued_for_review":unmapped["outcome"]=="unmapped" and bool(unmapped["review_queue_id"])},"outcomes":{"exact":exact["outcome"],"ambiguous":ambiguous["outcome"],"unmapped":unmapped["outcome"]},"review_queue_open":len(s.list_review_queue()),"map_version":s.list_mappings()["map_version"],"limitations":["illustrative local mappings only","no official national terminology or value set","no external terminology server connection"]}
def main():
 report=build_report(); out=Path("project_19_terminology/output"); out.mkdir(parents=True,exist_ok=True)
 (out/"terminology-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
 if not all(report["checks"].values()): raise SystemExit("Project 19 benchmark failed")
 print(out/"terminology-report.json")
if __name__=="__main__": main()
