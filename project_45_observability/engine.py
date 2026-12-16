from __future__ import annotations
from collections import defaultdict
from statistics import median
from typing import Any

DEFAULT_SLOS = {"availability_target": 0.995, "latency_p95_ms": 800.0, "error_rate_max": 0.05}

def _percentile(values: list[float], percentile: float) -> float:
    if not values: return 0.0
    ordered = sorted(values)
    index = max(0, min(len(ordered)-1, int((len(ordered)-1)*percentile + 0.999999)))
    return float(ordered[index])

def validate_events(events: list[dict[str, Any]]) -> None:
    required = {"service", "status_code", "latency_ms", "timestamp"}
    forbidden = {"patient", "patient_id", "payload", "request_body", "clinical_record"}
    for i, event in enumerate(events):
        missing = required - event.keys()
        if missing: raise ValueError(f"event[{i}] missing required fields: {', '.join(sorted(missing))}")
        if not isinstance(event["service"], str) or not event["service"].strip(): raise ValueError(f"event[{i}] service must be a non-empty string")
        if not isinstance(event["status_code"], int) or not 100 <= event["status_code"] <= 599: raise ValueError(f"event[{i}] status_code must be an HTTP status integer")
        if not isinstance(event["latency_ms"], (int,float)) or event["latency_ms"] < 0: raise ValueError(f"event[{i}] latency_ms must be non-negative")
        if not isinstance(event["timestamp"], str) or not event["timestamp"].strip(): raise ValueError(f"event[{i}] timestamp must be a non-empty string")
        if forbidden.intersection(event): raise ValueError(f"event[{i}] contains prohibited payload or patient-data fields")

def assess(events: list[dict[str, Any]], slos: dict[str,float] | None = None) -> dict[str,Any]:
    validate_events(events)
    targets = {**DEFAULT_SLOS, **(slos or {})}
    grouped: dict[str,list[dict[str,Any]]] = defaultdict(list)
    for event in events: grouped[event["service"]].append(event)
    services, incidents = [], []
    for service, rows in sorted(grouped.items()):
        total=len(rows); errors=sum(r["status_code"] >= 500 for r in rows); successes=total-errors
        availability=successes/total if total else 1.0; error_rate=errors/total if total else 0.0
        latencies=[float(r["latency_ms"]) for r in rows]; p95=_percentile(latencies,0.95); p50=float(median(latencies))
        signals=[]
        if availability < targets["availability_target"]: signals.append("availability_slo_breach")
        if error_rate > targets["error_rate_max"]: signals.append("elevated_5xx_rate")
        if p95 > targets["latency_p95_ms"]: signals.append("latency_slo_breach")
        if p95 > max(targets["latency_p95_ms"]*0.75,p50*4): signals.append("latency_tail_anomaly")
        severity="critical" if "availability_slo_breach" in signals and error_rate >= 0.20 else ("high" if signals else "none")
        services.append({"service":service,"sample_count":total,"availability":round(availability,4),"error_rate":round(error_rate,4),"latency_p50_ms":round(p50,2),"latency_p95_ms":round(p95,2),"signals":signals,"severity":severity,"slo":targets})
        if signals:
            incidents.append({"incident_id":f"SYN-{service.upper().replace('-','')}","service":service,"severity":severity,"signals":signals,"summary":f"{service} has {len(signals)} operational signal(s) in the synthetic observation window.","recommended_actions":["Inspect correlated traces and recent deployment changes.","Check dependency health and infrastructure saturation.","Assign an incident owner and record a human-approved mitigation."],"remediation_authorized":False})
    return {"report_version":"1.0","evidence_type":"synthetic_operational_telemetry","event_count":len(events),"service_count":len(services),"services":services,"incidents":incidents,"incident_count":len(incidents),"control_decision":"HUMAN_REVIEW_REQUIRED" if incidents else "NO_ALERT_IN_SYNTHETIC_WINDOW","automated_remediation_authorized":False,"guardrails":["No patient data or request payloads are accepted.","Metrics are based only on the supplied observation window.","An alert is a triage signal, not a confirmed root cause.","All remediation requires an accountable human operator."]}

def synthetic_events() -> list[dict[str,Any]]:
    events=[]
    for i in range(100):
        stamp=f"2026-12-15T10:{i//60:02d}:{i%60:02d}Z"
        events.append({"service":"api-gateway","status_code":200 if i%25 else 503,"latency_ms":120+(i%9)*18,"timestamp":stamp,"correlation_id":f"demo-{i:04d}"})
        events.append({"service":"sync-ingestion","status_code":200 if i%10 else 503,"latency_ms":1500 if i%8==0 else 180+(i%7)*25,"timestamp":stamp,"correlation_id":f"sync-{i:04d}"})
        events.append({"service":"content-service","status_code":200,"latency_ms":90+(i%5)*10,"timestamp":stamp,"correlation_id":f"content-{i:04d}"})
    return events
