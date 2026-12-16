"""Deterministic quality, safety and release-governance checks for AI services.

This is a portfolio reference implementation using synthetic evidence. It is not
a clinical validation framework, certification, or substitute for human approval.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class Thresholds:
    minimum_recall_at_k: float = 0.80
    minimum_abstention_accuracy: float = 0.90
    minimum_citation_precision: float = 0.80
    maximum_critical_open_incidents: int = 0
    maximum_high_open_incidents: int = 0
    minimum_data_completeness: float = 0.98
    minimum_lineage_coverage: float = 1.0


def _ratio(value: Any, field: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field} must be numeric") from None
    if not 0.0 <= result <= 1.0:
        raise ValueError(f"{field} must be between 0 and 1")
    return result


def evaluate_release(evidence: dict[str, Any], thresholds: Thresholds | None = None) -> dict[str, Any]:
    """Evaluate an AI service release against explicit, configurable controls."""
    t = thresholds or Thresholds()
    metrics = evidence.get("model_metrics", {})
    data = evidence.get("data_quality", {})
    incidents = evidence.get("incidents", [])
    controls: list[dict[str, Any]] = []

    def add(control_id: str, area: str, actual: Any, operator: str, expected: Any, passed: bool, note: str) -> None:
        controls.append({
            "control_id": control_id, "area": area, "actual": actual,
            "operator": operator, "threshold": expected,
            "status": "PASS" if passed else "FAIL", "note": note,
        })

    recall = _ratio(metrics.get("recall_at_k"), "model_metrics.recall_at_k")
    abstention = _ratio(metrics.get("abstention_accuracy"), "model_metrics.abstention_accuracy")
    citation = _ratio(metrics.get("citation_precision"), "model_metrics.citation_precision")
    completeness = _ratio(data.get("completeness"), "data_quality.completeness")
    lineage = _ratio(data.get("lineage_coverage"), "data_quality.lineage_coverage")
    add("AI-MET-001", "model_quality", recall, ">=", t.minimum_recall_at_k, recall >= t.minimum_recall_at_k, "Retrieval benchmark threshold; not clinical efficacy.")
    add("AI-SAF-001", "safety", abstention, ">=", t.minimum_abstention_accuracy, abstention >= t.minimum_abstention_accuracy, "Synthetic abstention benchmark; not clinical safety validation.")
    add("AI-CIT-001", "groundedness", citation, ">=", t.minimum_citation_precision, citation >= t.minimum_citation_precision, "Source-ID overlap only; not semantic citation entailment.")
    add("DATA-QLT-001", "data_quality", completeness, ">=", t.minimum_data_completeness, completeness >= t.minimum_data_completeness, "Required-field completeness on synthetic dataset.")
    add("DATA-LIN-001", "data_governance", lineage, ">=", t.minimum_lineage_coverage, lineage >= t.minimum_lineage_coverage, "Share of records with declared source lineage.")

    open_critical = sum(1 for x in incidents if x.get("status") != "closed" and x.get("severity") == "critical")
    open_high = sum(1 for x in incidents if x.get("status") != "closed" and x.get("severity") == "high")
    add("INC-CRIT-001", "incident_management", open_critical, "<=", t.maximum_critical_open_incidents, open_critical <= t.maximum_critical_open_incidents, "Open critical incidents block release.")
    add("INC-HIGH-001", "incident_management", open_high, "<=", t.maximum_high_open_incidents, open_high <= t.maximum_high_open_incidents, "Open high-severity incidents block release.")

    model_version = str(evidence.get("model_version", "")).strip()
    dataset_version = str(evidence.get("dataset_version", "")).strip()
    owner = str(evidence.get("accountable_owner", "")).strip()
    for control_id, area, value, note in [
        ("GOV-MOD-001", "model_governance", model_version, "Model version must be recorded."),
        ("GOV-DAT-001", "data_governance", dataset_version, "Dataset version must be recorded."),
        ("GOV-OWN-001", "accountability", owner, "An accountable human owner must be named."),
    ]:
        add(control_id, area, bool(value), "==", True, bool(value), note)

    failures = [c for c in controls if c["status"] == "FAIL"]
    return {
        "report_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "service": evidence.get("service", "unnamed-service"),
        "model_version": model_version or None,
        "dataset_version": dataset_version or None,
        "decision": "HOLD_FOR_HUMAN_REVIEW" if failures else "ELIGIBLE_FOR_HUMAN_APPROVAL",
        "automated_release_authorization": False,
        "summary": {"controls": len(controls), "passed": len(controls) - len(failures), "failed": len(failures)},
        "controls": controls,
        "required_human_approvals": ["clinical_or_programme_owner", "data_protection_or_security", "technical_service_owner"],
        "limitations": [
            "Synthetic demonstration only; thresholds are illustrative and require domain-owner approval.",
            "A passing report is not clinical validation, regulatory approval, or authorization to deploy.",
            "Automated checks cannot replace clinical, programme, security, privacy, or operational review.",
        ],
    }


def audit_event(action: str, actor: str, target: str, decision: str, timestamp: str | None = None) -> dict[str, str]:
    """Create a minimal structured audit event; persistence is intentionally external."""
    if not all(isinstance(x, str) and x.strip() for x in (action, actor, target, decision)):
        raise ValueError("action, actor, target and decision must be non-empty strings")
    return {
        "timestamp": timestamp or datetime.now(timezone.utc).isoformat(),
        "action": action, "actor": actor, "target": target, "decision": decision,
    }
