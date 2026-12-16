from __future__ import annotations

from typing import Any
import httpx
from project_45_observability.engine import assess
from project_46_control_plane.api import app as control_plane_app
from project_47_incident_intelligence.engine import analyze


async def execute_pipeline(events: list[dict[str, Any]], idempotency_key: str) -> dict[str, Any]:
    """Assess telemetry, ingest it through the Project 46 API, then analyze persisted incidents.

    Project 46 is called through its ASGI HTTP interface (not by calling its store directly),
    so request validation, idempotency, persistence and incident lifecycle behavior are exercised.
    """
    assessment = assess(events)
    transport = httpx.ASGITransport(app=control_plane_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://project46.internal") as client:
        ingest = await client.post(
            "/v1/telemetry/batches",
            headers={"Idempotency-Key": idempotency_key},
            json={"events": events},
        )
        if ingest.status_code >= 400:
            raise RuntimeError(f"Project 46 telemetry ingestion failed with HTTP {ingest.status_code}")
        incident_response = await client.get("/v1/incidents")
        if incident_response.status_code >= 400:
            raise RuntimeError(f"Project 46 incident query failed with HTTP {incident_response.status_code}")

    current_signals = {(item["service"], tuple(sorted(item["signals"]))) for item in assessment["incidents"]}
    persisted = incident_response.json()["items"]
    selected = [item for item in persisted if item["status"] != "resolved" and
                (item["service"], tuple(sorted(item["signals"]))) in current_signals]
    intelligence_input = [{
        "incident_id": item["incident_id"], "service": item["service"],
        "severity": item["severity"], "signals": item["signals"], "status": item["status"],
    } for item in selected]
    intelligence = analyze(intelligence_input)
    for result in intelligence["analyses"]:
        result["source_system"] = "project_46_control_plane"
        result["source_incident_id"] = result["incident_id"]
        result["evidence_provenance"] = [
            {"system": "project_45_observability", "service": result["service"],
             "signals": result["observed_signals"]},
            {"system": "project_46_control_plane", "incident_id": result["incident_id"],
             "status": result["status"]},
        ]
    return {
        "pipeline_version": "1.0",
        "evidence_type": "synthetic_operational_telemetry_and_incidents",
        "project_45_assessment": assessment,
        "project_46_ingestion": ingest.json(),
        "project_46_incidents_considered": len(selected),
        "project_47_intelligence": intelligence,
        "automated_remediation_authorized": False,
        "guardrails": [
            "Project 46 is invoked through its internal HTTP API boundary.",
            "Only structured synthetic operational telemetry is accepted.",
            "Signal matches establish provenance, not temporal or causal correlation.",
            "Root-cause hypotheses remain unconfirmed and require human investigation.",
            "No patient data, clinical payloads, paging or automated remediation are supported.",
        ],
    }
