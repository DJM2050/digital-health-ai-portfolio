"""Generate deterministic synthetic Project 18 mediation evidence."""
import json
from pathlib import Path
from .router import MediationGateway
def build_report():
 g=MediationGateway()
 g.register_adapter("demo-adapter",lambda e:{"accepted":True,"correlation_id":e["correlation_id"]})
 g.register_route("demo-route","demo-adapter",["encounter","referral"],2)
 delivered=g.dispatch("demo-route","encounter",{"eventId":"SYN-MSG-01"},"synthetic-eCHIS","idem-01","corr-demo-01")
 failed_gateway=MediationGateway()
 def unavailable(envelope): raise ConnectionError("synthetic downstream unavailable")
 failed_gateway.register_adapter("offline-adapter",unavailable)
 failed_gateway.register_route("offline-route","offline-adapter",["referral"],1)
 dead=failed_gateway.dispatch("offline-route","referral",{"eventId":"SYN-MSG-02"},"synthetic-DHIS2","idem-02","corr-demo-02")
 return {"project":"18","name":"Mediation & Routing Lab","data_mode":"synthetic-only","external_adapters_connected":False,"checks":{"correlation_propagated":delivered["correlation_id"]=="corr-demo-01","adapter_delivery":delivered["status"]=="delivered","dead_letter_created":dead["status"]=="dead_lettered","dead_letter_count":len(failed_gateway.list_dead_letters())},"delivery":delivered,"dead_letter":dead,"limitations":["in-memory state","synthetic adapters only","no real transport security or durable retry scheduler"]}
def main():
 report=build_report(); out=Path("project_18_mediation/output"); out.mkdir(parents=True,exist_ok=True)
 path=out/"mediation-report.json"; path.write_text(json.dumps(report,indent=2),encoding="utf-8")
 if not all(v for k,v in report["checks"].items() if isinstance(v,bool)): raise SystemExit("Project 18 evidence check failed")
 print(path)
if __name__=="__main__": main()
