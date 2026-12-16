"""Adapters for combining Project 35 and Project 38 synthetic evidence."""
from __future__ import annotations

from typing import Any


def build_integrated_evidence(
    project35_report: dict[str, Any],
    project38_quality_report: dict[str, Any],
    *,
    accountable_owner: str,
    incidents: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Normalize available demo reports without inventing missing quality evidence.

    Project 38 currently reports row acceptance counts, not field-level completeness
    or source lineage. Those controls are therefore explicitly marked unavailable
    and represented as zero for conservative release gating.
    """
    metrics = project35_report.get("metrics", {})
    required_metrics = ("recall_at_k", "abstention_accuracy", "citation_precision")
    missing_metrics = [key for key in required_metrics if key not in metrics]
    if missing_metrics:
        raise ValueError(f"Project 35 report missing metrics: {', '.join(missing_metrics)}")

    input_rows = int(project38_quality_report.get("input_rows", 0))
    accepted_rows = int(project38_quality_report.get("accepted_rows", 0))
    rejected_rows = int(project38_quality_report.get("rejected_rows", 0))
    if input_rows < 0 or accepted_rows < 0 or rejected_rows < 0:
        raise ValueError("Project 38 row counts cannot be negative")
    if accepted_rows + rejected_rows != input_rows:
        raise ValueError("Project 38 row counts are inconsistent")

    return {
        "service": "project35-digital-health-ai-assistant",
        "model_version": project35_report.get("retriever", "unversioned-retriever"),
        "dataset_version": str(project35_report.get("dataset_version", "")).strip(),
        "accountable_owner": accountable_owner,
        "model_metrics": {
            "recall_at_k": metrics["recall_at_k"],
            "abstention_accuracy": metrics["abstention_accuracy"],
            "citation_precision": metrics["citation_precision"],
        },
        "data_quality": {
            "completeness": 0.0,
            "lineage_coverage": 0.0,
            "available_evidence": {
                "project38_input_rows": input_rows,
                "project38_accepted_rows": accepted_rows,
                "project38_rejected_rows": rejected_rows,
            },
            "unavailable_controls": [
                "field_level_completeness",
                "record_source_lineage",
            ],
        },
        "incidents": incidents or [],
        "evidence_sources": [
            {"project": "35", "dataset_id": project35_report.get("dataset_id"), "case_count": project35_report.get("case_count")},
            {"project": "38", "input_rows": input_rows, "accepted_rows": accepted_rows, "rejected_rows": rejected_rows},
        ],
        "evidence_limitations": [
            "Project 38 currently provides accepted/rejected row counts, not field-level completeness or source lineage.",
            "Unknown data-quality controls are treated conservatively as failed; no values are fabricated.",
            "All source evidence is synthetic portfolio evidence, not live health-system data.",
        ],
    }
