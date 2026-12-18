import json
from pathlib import Path
from fastapi.testclient import TestClient
from .api import create_app

def main():
    token_roles={"synthetic-worker":"frontline_worker"}
    client=TestClient(create_app(token_roles_config=token_roles))
    response=client.post("/v1/assist",headers={"Authorization":"Bearer synthetic-worker"},
      json={"request_id":"synthetic-001","question":"summarize public guidance","language":"en"})
    report={"default_retrieval_probe":{"http_status":response.status_code,"body":response.json()},
      "data_mode":"synthetic-only","external_model_connected":False,
      "default_generation_mode":"extractive_reference"}
    out=Path("project_59_hep_assist_api_orchestration/output");out.mkdir(parents=True,exist_ok=True)
    (out/"api-orchestration-report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\\n",encoding="utf-8")
    print({"status":response.json()["status"],"generation_mode":response.json().get("generation_mode")})
if __name__=="__main__":main()
