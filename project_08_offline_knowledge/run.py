import argparse,json,os
from datetime import datetime,timezone,timedelta
from pathlib import Path
from .engine import issue_bundle,verify_bundle

def main():
 p=argparse.ArgumentParser(description="Issue and verify a synthetic offline knowledge bundle")
 p.add_argument("--output",type=Path,default=Path("project_08_offline_knowledge/output/demo-bundle.json")); a=p.parse_args()
 key=os.getenv("PROJECT08_DEMO_SIGNING_KEY","LOCAL-ONLY-DEMO-KEY-CHANGE-BEFORE-ANY-REAL-USE-000000000000").encode()
 now=datetime.now(timezone.utc); content=json.loads(Path("project_08_offline_knowledge/fixtures/content.json").read_text(encoding="utf-8"))
 bundle=issue_bundle(bundle_id="hew-field-job-aids",version="1.0.0",issued_at=now.isoformat(),expires_at=(now+timedelta(days=30)).isoformat(),content=content,key_id="local-demo-key-1",signing_key=key)
 report=verify_bundle(bundle,keyring={"local-demo-key-1":key},now=now.isoformat())
 a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
 print(json.dumps({"output":str(a.output),"verification":report},ensure_ascii=False))
if __name__=="__main__": main()
