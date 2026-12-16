import argparse,json
from pathlib import Path
from .engine import build_console
def main():
 p=argparse.ArgumentParser(); p.add_argument("--input",type=Path,default=Path("project_07_supervisor_console/fixtures/synthetic_snapshot.json")); p.add_argument("--output",type=Path,default=Path("project_07_supervisor_console/output/supervisor-console.json")); p.add_argument("--as-of",default="2026-12-16T12:00:00Z")
 a=p.parse_args(); report=build_console(json.loads(a.input.read_text(encoding="utf-8")),as_of=a.as_of)
 a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"output":str(a.output),"summary":report["summary"]}))
if __name__=="__main__": main()
