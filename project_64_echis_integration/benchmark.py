import json
from pathlib import Path
from .contract import InMemoryEventStore,CONTRACT_VERSION
from .project17_bridge import validate_against_project17
def main():
    event={"event_id":"synthetic-event-1","contract_version":CONTRACT_VERSION,"event_type":"household_visit",
      "occurred_at":"2026-01-01T10:00:00Z","source_system":"synthetic-client",
      "idempotency_key":"synthetic-key-1","data":{"synthetic":True,"facility_code":"SYN-FAC-01"}}
    store=InMemoryEventStore()
    bridge=validate_against_project17(event)
    report={"first":store.ingest(event),"replay":store.ingest(event),"event_count":store.count(),
      "project17_bridge":bridge,"official_contract":False,"live_endpoint_connected":False}
    out=Path("project_64_echis_integration/output");out.mkdir(parents=True,exist_ok=True)
    (out/"integration-report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print({"first":report["first"]["status"],"replay":report["replay"]["status"],
      "project17_compatibility":bridge["status"]})
if __name__=="__main__":main()
