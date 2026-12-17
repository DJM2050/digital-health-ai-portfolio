import json
from pathlib import Path
from .simulator import build_report
def main():
 r=build_report();p=Path("project_33_qa_field_simulation/output");p.mkdir(parents=True,exist_ok=True);(p/"field-simulation-report.json").write_text(json.dumps(r,indent=2)+"\n");print({"scenarios":r["scenarios"],"passed":r["passed"]})
if __name__=="__main__":main()
