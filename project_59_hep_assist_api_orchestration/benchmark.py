import json
from pathlib import Path
from fastapi.testclient import TestClient
from .api import create_app
def main():
    client=TestClient(create_app())
    results={"no_source_case":client.post("/v1/assist",json={"request_id":"synthetic-001","question":"summarize public guidance","language":"en"}).json(),
      "clinical_request":client.post("/v1/assist",json={"request_id":"synthetic-002","question":"diagnose my illness","language":"en"}).json(),
      "data_mode":"synthetic-only","external_model_connected":False}
    out=Path("project_59_hep_assist_api_orchestration/output");out.mkdir(parents=True,exist_ok=True)
    (out/"api-orchestration-report.json").write_text(json.dumps(results,indent=2)+"\n")
    print({"cases":2,"clinical_decision_support":False})
if __name__=="__main__":main()
