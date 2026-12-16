import argparse, json
from pathlib import Path
from .engine import assess, synthetic_events

def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--output",default="project_45_observability/output/assessment.json"); args=parser.parse_args()
    report=assess(synthetic_events()); path=Path(args.output); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(f"Wrote {path}: {report['service_count']} services, {report['incident_count']} incidents")
if __name__=="__main__": main()
