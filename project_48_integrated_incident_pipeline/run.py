import asyncio
import json
from pathlib import Path
from project_45_observability.engine import synthetic_events
from .pipeline import execute_pipeline


def main():
    report = asyncio.run(execute_pipeline(synthetic_events(), "project48-ci-synthetic-batch"))
    path = Path("project_48_integrated_incident_pipeline/output/integrated-pipeline-report.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"report": str(path), "events": report["project_45_assessment"]["event_count"],
                      "incidents": report["project_46_incidents_considered"],
                      "automated_remediation_authorized": False}))


if __name__ == "__main__":
    main()
