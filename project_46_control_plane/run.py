import json
from pathlib import Path
from project_45_observability.engine import synthetic_events
from project_46_control_plane.engine import service_assessment
from project_46_control_plane.store import OperationsStore

def main():
    store=OperationsStore(":memory:")
    report=service_assessment(synthetic_events())
    result=store.ingest("project46-ci-synthetic-batch",report)
    output={"evidence_type":"synthetic_control_plane_demo","telemetry_event_count":report["event_count"],"ingest_result":result,"incident_metrics":store.metrics(),"automated_remediation_authorized":False}
    path=Path("project_46_control_plane/output/control-plane-evidence.json")
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(output,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(output,indent=2))
if __name__=="__main__": main()
