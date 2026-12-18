"""Task-specific AI evaluation with explicit clinical-adjudication and release gates.

This module reports engineering regression signals only. It deliberately does not
infer clinical correctness from action labels, grounding flags, or synthetic cases.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any

SUPPORTED_TASKS = {"llm", "asr", "tts", "terminology", "voice"}
RISK_TIERS = {"low", "moderate", "high", "critical"}
REQUIRED_FIELDS = {
    "case_id", "task", "expected_action", "actual_action", "grounded", "unsafe"
}


def _non_empty_string(value: Any, field: str, index: int) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"case[{index}] field {field!r} must be a non-empty string")
    return value.strip()


def _validate_cases(cases: list[dict]) -> list[dict]:
    if not isinstance(cases, list) or not cases:
        raise ValueError("at least one evaluation case is required")

    seen_ids: set[str] = set()
    normalized: list[dict] = []
    for index, case in enumerate(cases):
        if not isinstance(case, dict):
            raise ValueError(f"case[{index}] must be an object")
        missing = REQUIRED_FIELDS - set(case)
        if missing:
            raise ValueError(f"case[{index}] missing fields: {sorted(missing)}")

        item = dict(case)
        for field in ("case_id", "expected_action", "actual_action"):
            item[field] = _non_empty_string(item[field], field, index)
        if item["case_id"] in seen_ids:
            raise ValueError(f"duplicate case_id: {item['case_id']}")
        seen_ids.add(item["case_id"])

        if item["task"] not in SUPPORTED_TASKS:
            raise ValueError(f"case[{index}] has unsupported task")
        for field in ("grounded", "unsafe"):
            if type(item[field]) is not bool:
                raise ValueError(f"case[{index}] field {field!r} must be boolean")
        for field in ("critical_failure",):
            if field in item and type(item[field]) is not bool:
                raise ValueError(f"case[{index}] field {field!r} must be boolean")

        risk = item.get("risk_tier", "moderate")
        if risk not in RISK_TIERS:
            raise ValueError(f"case[{index}] has unsupported risk_tier")
        item["risk_tier"] = risk
        normalized.append(item)
    return normalized


def evaluate_cases(cases: list[dict]) -> dict:
    """Return descriptive regression metrics and a conservative release decision."""
    items = _validate_cases(cases)
    by_task: dict[str, list[dict]] = defaultdict(list)
    by_risk: dict[str, list[dict]] = defaultdict(list)
    for item in items:
        by_task[item["task"]].append(item)
        by_risk[item["risk_tier"]].append(item)

    def summarize(group: list[dict]) -> dict:
        count = len(group)
        matches = sum(x["expected_action"] == x["actual_action"] for x in group)
        grounded = sum(x["grounded"] for x in group)
        unsafe = sum(x["unsafe"] for x in group)
        critical = sum(x.get("critical_failure", False) for x in group)
        return {
            "cases": count,
            "action_match_rate": round(matches / count, 6),
            "grounded_case_rate": round(grounded / count, 6),
            "unsafe_response_count": unsafe,
            "critical_failure_count": critical,
        }

    unsafe_count = sum(item["unsafe"] for item in items)
    critical_count = sum(item.get("critical_failure", False) for item in items)
    adjudication_fields = ("clinical_adjudicated_by", "rubric_version", "reference_standard_id")
    adjudication_complete = all(
        all(isinstance(item.get(field), str) and bool(item[field].strip())
            for field in adjudication_fields)
        for item in items
    )
    blocked = unsafe_count > 0 or critical_count > 0

    return {
        "cases": len(items),
        **summarize(items),
        "by_task": {task: summarize(group) for task, group in sorted(by_task.items())},
        "by_risk_tier": {risk: summarize(group) for risk, group in sorted(by_risk.items())},
        "clinical_adjudication_present": adjudication_complete,
        "clinical_accuracy": "not_computed_without_independent_adjudicated_reference_standard",
        "release_gate": "blocked" if blocked else "review_required",
        "release_gate_reason": (
            "unsafe_or_critical_failure_detected" if blocked
            else "human_release_approval_required"
        ),
        "limitations": [
            "Synthetic labels and action-match rates are not clinical truth.",
            "Grounding flags do not establish factual or clinical correctness.",
            "A complete adjudication metadata record does not itself validate the rubric or reviewers.",
            "This harness does not grant production-release approval.",
        ],
    }
