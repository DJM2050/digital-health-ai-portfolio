from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import json

REQUIRED = {
    "ai_evaluation": "project35-evaluation-report.json",
    "data_quality": "project-38-public-health-analytics/output/data_quality_report.json",
    "forecast": "project-38-public-health-analytics/output/forecast_evaluation.json",
    "ai_governance": "project39-integrated-governance-report.json",
    "operational_ml": "project_43_operational_mlops/output/evaluation-report.json",
    "operations": "project_46_control_plane/output/control-plane-evidence.json",
    "incident_pipeline": "project_48_integrated_incident_pipeline/output/integrated-pipeline-report.json",
    "programme_scorecard": "project_49_programme_performance/output/programme-scorecard.json",
}


def _read(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Evidence file must contain a JSON object: {path}")
    return value


def build_executive_report(evidence: dict[str, dict[str, Any] | None], generated_at: str | None = None) -> dict[str, Any]:
    missing = sorted(name for name in REQUIRED if evidence.get(name) is None)
    ai = evidence.get("ai_evaluation") or {}
    quality = evidence.get("data_quality") or {}
    forecast = evidence.get("forecast") or {}
    governance = evidence.get("ai_governance") or {}
    ml = evidence.get("operational_ml") or {}
    operations = evidence.get("operations") or {}
    pipeline = evidence.get("incident_pipeline") or {}
    programme = evidence.get("programme_scorecard") or {}

    metrics = ai.get("metrics", {})
    quality_total = int(quality.get("input_rows", quality.get("total_rows", 0)) or 0)
    quality_accepted = int(quality.get("accepted_rows", 0) or 0)
    quality_rejected = int(quality.get("rejected_rows", 0) or 0)
    if min(quality_total, quality_accepted, quality_rejected) < 0 or quality_accepted + quality_rejected > quality_total:
        raise ValueError("Data-quality evidence counts are invalid")

    gov_decision = governance.get("decision", "UNKNOWN")
    ml_decision = (ml.get("governance") or {}).get("decision", "UNKNOWN")
    incident_count = int((operations.get("incident_metrics") or {}).get("active_incidents", 0) or 0)
    pipeline_incidents = int(pipeline.get("project_46_incidents_considered", 0) or 0)
    scorecard = programme.get("indicator_scorecard", [])
    if not isinstance(scorecard, list):
        raise ValueError("Programme scorecard indicator_scorecard must be a list")

    evidence_rows = []
    for key, path in REQUIRED.items():
        present = evidence.get(key) is not None
        evidence_rows.append({"domain": key, "source": path, "status": "PRESENT_SYNTHETIC" if present else "MISSING", "decision_use": "reference evidence only"})

    holds = []
    if missing:
        holds.append("Required evidence inputs are missing; executive assessment is incomplete.")
    if gov_decision not in ("ELIGIBLE_FOR_HUMAN_APPROVAL", "PASS"):
        holds.append(f"AI governance decision is {gov_decision}; retain human review hold.")
    if ml_decision != "APPROVED":
        holds.append(f"Operational ML decision is {ml_decision}; no model release is authorized.")
    if incident_count or pipeline_incidents:
        holds.append("Operational incident evidence requires accountable human triage.")

    status = "INCOMPLETE" if missing else ("HUMAN_REVIEW_REQUIRED" if holds else "READY_FOR_EXECUTIVE_REVIEW")
    return {
        "report_version": "1.0",
        "platform": "Project 50 — Executive Digital Health Programme Intelligence",
        "evidence_class": "synthetic_portfolio_integration",
        "generated_at": generated_at or datetime.now(timezone.utc).isoformat(),
        "overall_status": status,
        "decision_boundary": "Management review aid only; not a programme command system, clinical decision system, funding decision or deployment authorization.",
        "executive_snapshot": {
            "ai_evaluation_case_count": ai.get("case_count"),
            "ai_citation_precision": metrics.get("citation_precision"),
            "ai_abstention_accuracy": metrics.get("abstention_accuracy"),
            "data_quality_input_rows": quality_total,
            "data_quality_accepted_rows": quality_accepted,
            "data_quality_rejected_rows": quality_rejected,
            "data_quality_acceptance_rate": round(quality_accepted / quality_total, 4) if quality_total else None,
            "forecast_series_evaluated": forecast.get("series_evaluated"),
            "ai_governance_decision": gov_decision,
            "ai_governance_controls_passed": (governance.get("summary") or {}).get("passed"),
            "ai_governance_controls_failed": (governance.get("summary") or {}).get("failed"),
            "operational_ml_decision": ml_decision,
            "operational_ml_holdout_rows": (ml.get("dataset") or {}).get("holdout_rows"),
            "active_incidents": incident_count,
            "integrated_pipeline_incidents_considered": pipeline_incidents,
            "programme_observations_accepted": programme.get("accepted_observations"),
            "programme_indicators": len(scorecard),
        },
        "management_attention": holds,
        "evidence_register": evidence_rows,
        "domain_summaries": {
            "ai_quality": {"case_count": ai.get("case_count"), "metrics": metrics, "source": REQUIRED["ai_evaluation"]},
            "data_and_forecast": {"quality": quality, "forecast": forecast, "source": [REQUIRED["data_quality"], REQUIRED["forecast"]]},
            "ai_governance": {"decision": gov_decision, "summary": governance.get("summary", {}), "automated_release_authorization": governance.get("automated_release_authorization", False), "source": REQUIRED["ai_governance"]},
            "operational_ml": {"evaluation": ml.get("evaluation", {}), "governance": ml.get("governance", {}), "source": REQUIRED["operational_ml"]},
            "service_operations": {"incident_metrics": operations.get("incident_metrics", {}), "pipeline_incidents_considered": pipeline_incidents, "source": [REQUIRED["operations"], REQUIRED["incident_pipeline"]]},
            "programme_performance": {"accepted_observations": programme.get("accepted_observations"), "indicator_scorecard": scorecard, "reporting_quality": programme.get("reporting_quality", {}), "source": REQUIRED["programme_scorecard"]},
        },
        "controls": {
            "automated_release_authorized": False,
            "automated_remediation_authorized": False,
            "clinical_use_permitted": False,
            "funding_allocation_permitted": False,
            "patient_level_data_present": False,
            "human_accountability_required": True,
        },
        "limitations": [
            "All integrated inputs are generated from synthetic or hand-authored portfolio fixtures; none is a live health-system feed.",
            "The executive layer aggregates existing evidence and does not independently validate clinical, programme or model outcomes.",
            "Missing evidence is reported as missing and is never silently interpreted as a pass.",
            "Regional programme variation is descriptive and does not establish equity, causation or service impact.",
            "Operational incidents and investigation hypotheses require human verification; automated remediation is disabled.",
            "No real patient data, official DHIS2/eCHIS integration, donor reporting or production telemetry is included.",
        ],
    }


def load_evidence(root: Path) -> dict[str, dict[str, Any] | None]:
    return {key: _read(root / relative) for key, relative in REQUIRED.items()}


def render_html(report: dict[str, Any]) -> str:
    import html
    snapshot = report["executive_snapshot"]
    cards = "".join(f"<article><span>{html.escape(str(k.replace('_', ' ').title()))}</span><strong>{html.escape(str(v if v is not None else 'Not available'))}</strong></article>" for k, v in snapshot.items())
    attention = "".join(f"<li>{html.escape(item)}</li>" for item in report["management_attention"]) or "<li>No hold signal in supplied demonstration evidence; human review still applies.</li>"
    rows = "".join(f"<tr><td>{html.escape(row['domain'])}</td><td>{html.escape(row['status'])}</td><td>{html.escape(row['source'])}</td></tr>" for row in report["evidence_register"])
    indicators = "".join(f"<li>{html.escape(str(row.get('indicator', 'unnamed')))}: {html.escape(str(row.get('performance_band', 'descriptive')))}</li>" for row in report["domain_summaries"]["programme_performance"]["indicator_scorecard"]) or "<li>No indicator scorecard available.</li>"
    limits = "".join(f"<li>{html.escape(item)}</li>" for item in report["limitations"])
    return f"""<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{html.escape(report['platform'])}</title><style>body{{font:15px system-ui,sans-serif;margin:0;background:#f3f5f8;color:#182333}}main{{max-width:1180px;margin:auto;padding:28px}}header{{background:#14243b;color:white;padding:28px;border-radius:14px}}.status{{font-weight:700;font-size:1.2rem}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin:20px 0}}article,section{{background:white;border:1px solid #dce2ea;border-radius:12px;padding:16px}}article span{{display:block;color:#59677a;font-size:.85rem}}article strong{{display:block;font-size:1.35rem;margin-top:8px;overflow-wrap:anywhere}}table{{width:100%;border-collapse:collapse}}td,th{{text-align:left;padding:10px;border-bottom:1px solid #e5e9ef}}.muted{{color:#5b6675}}@media(max-width:600px){{main{{padding:14px}}}}</style><main><header><div>PROJECT 50 · EXECUTIVE VIEW</div><h1>{html.escape(report['platform'])}</h1><div class='status'>Status: {html.escape(report['overall_status'])}</div><p>{html.escape(report['decision_boundary'])}</p><small>Generated {html.escape(report['generated_at'])} · Synthetic portfolio evidence</small></header><div class='grid'>{cards}</div><section><h2>Management attention</h2><ul>{attention}</ul></section><section><h2>Programme indicator scorecard</h2><ul>{indicators}</ul></section><section><h2>Evidence provenance</h2><table><thead><tr><th>Domain</th><th>Status</th><th>Source artifact</th></tr></thead><tbody>{rows}</tbody></table></section><section><h2>Interpretation limits</h2><ul>{limits}</ul></section><p class='muted'>This is a local evidence viewer, not a production monitoring or decision platform.</p></main></html>"""
