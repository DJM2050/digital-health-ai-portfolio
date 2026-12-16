"""Deterministic synthetic aggregate exchange evidence report."""
import json
from pathlib import Path
from .service import ExchangeService
PAYLOAD={"dataSet":"SYNTH-DS-MNCH-MONTHLY","period":"202612","orgUnit":"SYNTH-OU-001","dataValues":[{"dataElement":"SYNTH-DE-ANC1","value":"120"},{"dataElement":"SYNTH-DE-FACDEL","value":"42"},{"dataElement":"SYNTH-DE-PNC48H","value":"35"}]}
def run(output="project_16_dhis2_exchange/output/exchange-report.json"):
 service=ExchangeService(); accepted=service.import_payload(PAYLOAD,"ci-synthetic-operator")
 duplicate=service.import_payload(PAYLOAD,"ci-synthetic-operator")
 rejected=service.import_payload({**PAYLOAD,"period":"202613"},"ci-synthetic-operator")
 exported=service.export_payload(accepted["import_id"])
 report={"project":"16","metadata_version":"demo-2026.1","data_mode":"synthetic-only","accepted_import":accepted["status"],"duplicate_detected":duplicate["duplicate"],"rejected_import":rejected["status"],"export_roundtrip_matches":exported["payload"]==PAYLOAD}
 p=Path(output); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8"); return report
if __name__=="__main__": print(json.dumps(run(),indent=2))
