import json,sqlite3,tempfile
from pathlib import Path
from .dr import backup_sqlite,verify_sqlite,restore_sqlite
def main():
 with tempfile.TemporaryDirectory() as d:
  src=Path(d)/"source.db";dst=Path(d)/"backup.db";restored=Path(d)/"restored.db"
  with sqlite3.connect(src) as db:db.execute("create table synthetic_events(id integer primary key,value text)");db.execute("insert into synthetic_events(value) values('demo')")
  b=backup_sqlite(src,dst);v=verify_sqlite(dst);restore=restore_sqlite(dst,restored)
  out={"backup":b,"verification":v,"restore":restore,"restore_test":"integrity_verified","production_dr_claim":False}
  p=Path("project_32_sovereign_deployment_dr/output");p.mkdir(parents=True,exist_ok=True);(p/"dr-evidence.json").write_text(json.dumps(out,indent=2)+"\n");print({"integrity":v["integrity"],"sha256":b["sha256"]})
if __name__=="__main__":main()
