import json
from pathlib import Path
from .readiness import evaluate_readiness
def main():
    report={"assessment":evaluate_readiness({}),"environment":"local reference profile",
      "government_collaboration":"not_claimed","infrastructure_access":"not_performed"}
    out=Path("project_61_sovereign_ai_eaii_moh/output");out.mkdir(parents=True,exist_ok=True)
    (out/"sovereign-readiness.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print({"decision":report["assessment"]["decision"],"missing":len(report["assessment"]["missing_controls"])})
if __name__=="__main__":main()
