import json
from pathlib import Path
from .gateway import GovernedGateway
def main():
 g=GovernedGateway("benchmark-token");r=g.route("Summarize synthetic policy metadata","synthetic_document_summary",{"actor_id":"demo-reviewer","role":"reviewer"},"benchmark-token")
 p=Path("project_25_governed_model_gateway/output");p.mkdir(parents=True,exist_ok=True);(p/"gateway-policy-report.json").write_text(json.dumps({"route":r,"policy_events":g.events,"external_calls":0},indent=2)+"\n");print({"provider":r["provider"],"external_calls":0})
if __name__=="__main__":main()
