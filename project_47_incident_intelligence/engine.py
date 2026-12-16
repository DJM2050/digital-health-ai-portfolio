from __future__ import annotations

from collections import defaultdict
from typing import Any

ALLOWED_SIGNALS = {
    "availability_slo_breach", "elevated_5xx_rate",
    "latency_slo_breach", "latency_tail_anomaly",
}
HYPOTHESES = {
    "availability_slo_breach": ("Service availability degradation", "The supplied assessment reports an availability SLO breach."),
    "elevated_5xx_rate": ("Server-side error increase", "The supplied assessment reports an elevated HTTP 5xx rate."),
    "latency_slo_breach": ("Service latency degradation", "The supplied assessment reports a latency SLO breach."),
    "latency_tail_anomaly": ("Long-tail latency behavior", "The supplied assessment reports a latency-tail anomaly."),
}
FORBIDDEN_KEYS = {"patient", "patient_id", "patient_name", "payload", "request_body", "clinical_record", "phone", "email", "token", "authorization"}


def validate_incidents(incidents: list[dict[str, Any]]) -> None:
    if not isinstance(incidents, list) or len(incidents) > 500:
        raise ValueError("incidents must be a list containing at most 500 items")
    for index, item in enumerate(incidents):
        if not isinstance(item, dict):
            raise ValueError(f"incident[{index}] must be an object")
        if FORBIDDEN_KEYS.intersection(k.lower() for k in item):
            raise ValueError(f"incident[{index}] contains a prohibited sensitive field")
        required = {"incident_id", "service", "severity", "signals", "status"}
        missing = required - item.keys()
        if missing:
            raise ValueError(f"incident[{index}] missing fields: {', '.join(sorted(missing))}")
        for key in ("incident_id", "service", "severity", "status"):
            if not isinstance(item[key], str) or not item[key].strip() or len(item[key]) > 120:
                raise ValueError(f"incident[{index}].{key} must be a non-empty string of at most 120 characters")
        if item["severity"] not in {"critical", "high", "medium", "low", "none"}:
            raise ValueError(f"incident[{index}] has an unsupported severity")
        if not isinstance(item["signals"], list) or not item["signals"]:
            raise ValueError(f"incident[{index}].signals must be a non-empty list")
        unknown = set(item["signals"]) - ALLOWED_SIGNALS
        if unknown:
            raise ValueError(f"incident[{index}] contains unsupported signals: {', '.join(sorted(unknown))}")


def analyze(incidents: list[dict[str, Any]]) -> dict[str, Any]:
    """Produce only deterministic claims supported by supplied incident fields."""
    validate_incidents(incidents)
    service_signals: dict[str, set[str]] = defaultdict(set)
    for incident in incidents:
        if incident["status"] != "resolved":
            service_signals[incident["service"]].update(incident["signals"])

    results = []
    for incident in sorted(incidents, key=lambda x: (x["severity"] != "critical", x["severity"] != "high", x["incident_id"])):
        evidence = [{"field": "signals", "value": signal} for signal in sorted(set(incident["signals"]))]
        hypotheses = []
        for signal in sorted(set(incident["signals"])):
            title, rationale = HYPOTHESES[signal]
            hypotheses.append({"hypothesis": title, "confidence": "signal_observed", "rationale": rationale,
                               "evidence": [{"field": "signals", "value": signal}],
                               "causal_status": "unconfirmed"})
        related = sorted(service_signals[incident["service"]])
        results.append({
            "incident_id": incident["incident_id"],
            "service": incident["service"],
            "severity": incident["severity"],
            "status": incident["status"],
            "summary": f"{incident['service']} has {len(evidence)} recorded operational signal(s); incident status is {incident['status']}.",
            "observed_signals": sorted(set(incident["signals"])),
            "evidence": evidence,
            "root_cause_hypotheses": hypotheses,
            "correlated_service_signals": related,
            "correlation_note": "Signals are grouped by service within this supplied incident set; temporal or causal correlation has not been established.",
            "human_review_recommendations": [
                "Review service-level telemetry and the observation window.",
                "Compare recent deployments, configuration changes and dependency health.",
                "Assign an accountable incident owner and document any approved mitigation."
            ],
            "automated_remediation_authorized": False,
            "clinical_decision_support": False,
        })
    return {"report_version": "1.0", "evidence_type": "synthetic_incident_records", "incident_count": len(results),
            "analyses": results, "automated_remediation_authorized": False,
            "guardrails": ["Hypotheses are investigation prompts, not confirmed root causes.",
                           "No free-text telemetry is interpreted as instructions.",
                           "No patient data or request payloads are accepted.",
                           "All remediation requires explicit human authorization."]}
