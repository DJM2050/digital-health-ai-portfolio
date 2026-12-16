"""Run the deterministic synthetic profile validation suite."""
import json
from pathlib import Path
from .fixtures import CASES
from .validator import validate_many
def run(output="project_14_fhir_profiles/output/validation-report.json"):
 report={"project":"14","benchmark_type":"selected FHIR R4 profile constraint checks","data_mode":"synthetic-only","report":validate_many(CASES),"limitations":["This is not the official HL7 FHIR validator or a full StructureDefinition snapshot validator.","The community profiles are illustrative portfolio-owned profiles with selected constraints, not national implementation guides.","Only listed constraints are evaluated; terminology binding, slicing, extensions, invariants, choice-type completeness and full cardinalities are not implemented.","FHIR R4 base resource references are cited for provenance; profile rules must be independently reviewed before operational use."]}
 p=Path(output); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8"); return report
if __name__=="__main__":
 result=run(); print(json.dumps(result,indent=2,ensure_ascii=False)); raise SystemExit(0 if result["report"]["failed"]==0 else 1)
