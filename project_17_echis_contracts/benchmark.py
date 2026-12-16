"""Reproducible synthetic eCHIS contract compatibility evidence."""
import json
from pathlib import Path
from .contracts import compatibility
from .validator import validate_event
from .service import ContractService
EVENT={"eventId":"SYNTH-BENCH-01","eventType":"household_visit","eventDate":"2026-12-16","facilityCode":"SYNTH-FAC-01","payloadVersion":"1.0.0","data":{"visitCount":1}}
def run(output="project_17_echis_contracts/output/contract-report.json"):
 service=ContractService(); accepted=service.ingest(EVENT,"1.0.0","ci-synthetic-actor")
 rejected=service.ingest({**EVENT,"eventDate":"invalid"},"1.0.0","ci-synthetic-actor")
 report={"project":"17","data_mode":"synthetic-only","valid_v1":validate_event(EVENT,"1.0.0")["valid"],"v1_to_v1_1":compatibility("1.0.0","1.1.0"),"v1_1_to_v2":compatibility("1.1.0","2.0.0"),"accepted_event":accepted["status"],"invalid_event":rejected["status"],"quarantined_errors":len(service.list_errors())}
 p=Path(output); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8"); return report
if __name__=="__main__": print(json.dumps(run(),indent=2))
