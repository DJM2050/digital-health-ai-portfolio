import json
from pathlib import Path
from .engine import analyze


def main():
    incidents = [
        {"incident_id": "SYN-API-001", "service": "api-gateway", "severity": "high", "signals": ["elevated_5xx_rate", "latency_slo_breach"], "status": "open"},
        {"incident_id": "SYN-SYNC-001", "service": "sync-ingestion", "severity": "critical", "signals": ["availability_slo_breach", "elevated_5xx_rate"], "status": "acknowledged"},
    ]
    report = analyze(incidents)
    output = Path("project_47_incident_intelligence/output/incident-intelligence-report.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"report": str(output), "incident_count": report["incident_count"], "automated_remediation_authorized": False}))


if __name__ == "__main__":
    main()
