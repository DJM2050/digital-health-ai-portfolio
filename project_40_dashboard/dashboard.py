"""Build a static operational dashboard from synthetic CI evidence."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def build_payload(ai: dict[str, Any], quality: dict[str, Any], forecast: dict[str, Any], governance: dict[str, Any]) -> dict[str, Any]:
    total = int(quality.get("input_rows", 0))
    accepted = int(quality.get("accepted_rows", 0))
    rejected = int(quality.get("rejected_rows", 0))
    if min(total, accepted, rejected) < 0 or accepted + rejected != total:
        raise ValueError("Project 38 quality counts are invalid or inconsistent")
    metrics = ai.get("metrics", {})
    required = ("recall_at_k", "precision_at_k", "mrr", "citation_precision", "abstention_accuracy")
    missing = [name for name in required if name not in metrics]
    if missing:
        raise ValueError(f"Project 35 metrics missing: {', '.join(missing)}")
    series = forecast.get("results", [])
    governance_summary = governance.get("summary", {})
    return {
        "dashboard_version": "1.0",
        "evidence_class": "synthetic_portfolio_demo",
        "generated_at": governance.get("generated_at"),
        "kpis": {
            "ai_recall_at_k": metrics["recall_at_k"],
            "ai_precision_at_k": metrics["precision_at_k"],
            "ai_mrr": metrics["mrr"],
            "citation_precision": metrics["citation_precision"],
            "abstention_accuracy": metrics["abstention_accuracy"],
            "data_input_rows": total,
            "data_accepted_rows": accepted,
            "data_rejected_rows": rejected,
            "data_acceptance_rate": round(accepted / total, 4) if total else 0.0,
            "forecast_series_evaluated": int(forecast.get("series_evaluated", len(series))),
            "governance_controls_passed": int(governance_summary.get("passed", 0)),
            "governance_controls_failed": int(governance_summary.get("failed", 0)),
        },
        "ai_evaluation": {"case_count": ai.get("case_count"), "metrics": metrics},
        "data_quality": quality,
        "forecast_evaluation": forecast,
        "governance": {
            "decision": governance.get("decision", "UNKNOWN"),
            "summary": governance_summary,
            "controls": governance.get("controls", []),
            "limitations": governance.get("limitations", []),
            "automated_release_authorization": governance.get("automated_release_authorization", False),
        },
        "regional_forecast_errors": [
            {"region": row["region"], "indicator": row["indicator"], **row["metrics"]}
            for row in series
        ],
        "guardrails": [
            "Synthetic data only; no patient-level or operational health-system data.",
            "Dashboard visualizes test evidence; it is not a clinical, programme or operational command system.",
            "Forecast baseline is not validated for planning or patient-care decisions.",
            "Governance eligibility never grants automated release authorization.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ai-report", type=Path, required=True)
    parser.add_argument("--quality-report", type=Path, required=True)
    parser.add_argument("--forecast-report", type=Path, required=True)
    parser.add_argument("--governance-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("project_40_dashboard/dashboard-data.json"))
    args = parser.parse_args()
    payload = build_payload(*(json.loads(path.read_text(encoding="utf-8")) for path in (
        args.ai_report, args.quality_report, args.forecast_report, args.governance_report
    )))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "kpis": payload["kpis"], "governance_decision": payload["governance"]["decision"]}, indent=2))


if __name__ == "__main__":
    main()
