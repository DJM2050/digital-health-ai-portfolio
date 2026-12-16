"""Deterministic synthetic mapping evidence report."""
import json
from pathlib import Path
from .mapper import map_message
SAMPLES=[
 ("adt-registration","MSH|^~\\\\&|SYNTH|SYNTH|DEMO|DEMO|20261216||ADT^A01|BENCH-ADT-01|P|2.5\rPID|1||SYNTH-P-100"),
 ("oru-numeric","MSH|^~\\\\&|SYNTH|SYNTH|DEMO|DEMO|20261216||ORU^R01|BENCH-ORU-01|P|2.5\rPID|1||SYNTH-P-101\rOBX|1|NM|8480-6^Systolic blood pressure^LN||120|mmHg|||N||F"),
 ("oru-unsupported-value","MSH|^~\\\\&|SYNTH|SYNTH|DEMO|DEMO|20261216||ORU^R01|BENCH-ORU-02|P|2.5\rPID|1||SYNTH-P-102\rOBX|1|RP|SYNTH-CODE^Unsupported demo^SYNTH||x||||||F")
]
def run(output="project_15_hl7_fhir_mapping/output/reconciliation-report.json"):
 results=[]
 for case_id,message in SAMPLES:
  result=map_message(message)
  results.append({"case_id":case_id,"status":result["status"],"mapped_observation_count":result["mapped_observation_count"],"error_codes":[e["code"] for e in result["errors"]],"provenance_entries":len(result["field_provenance"])})
 report={"project":"15","mapping_version":"1.0.0","data_mode":"synthetic-only","sample_count":len(results),"results":results,"limitations":["Synthetic HL7 v2 messages only.","Mapping covers a constrained ADT/ORU subset and selected PID/OBX fields.","No live FHIR server, DHIS2, eCHIS or OpenHIM integration."]}
 p=Path(output); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
 return report
if __name__=="__main__": print(json.dumps(run(),indent=2,ensure_ascii=False))
