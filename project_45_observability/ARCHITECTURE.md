# Project 45 architecture and operating model

1. A telemetry adapter supplies service name, timestamp, HTTP status, latency and optional correlation ID. The current implementation accepts a JSON list; live exporters are future work.
2. Schema validation rejects incomplete, invalid and patient/payload-bearing records.
3. The engine calculates availability, 5xx rate, p50/p95 latency and configured SLO comparisons per service.
4. Deterministic rules create incident candidates with severity and investigation steps.
5. Operators review signals, establish root cause, assign an owner and approve any mitigation.

## Demonstration SLOs
Defaults are 99.5% availability, 5% maximum 5xx rate and 800 ms p95 latency. These are example thresholds, not recommended production targets. Metrics apply only to the supplied window; this release does not calculate rolling 30-day error-budget burn rates.

## Controls
- No request bodies, clinical records or patient identifiers are accepted.
- Alerts are triage signals, not confirmed root causes.
- No automatic restart, rollback, configuration change or data mutation is performed.
- Production requires signed telemetry provenance, synchronized clocks, retention controls and access logging.

## Production-readiness backlog
1. Add OpenTelemetry SDK/exporter adapters, Prometheus metrics and trace-context propagation.
2. Add persistent incident state, deduplication, alert routing and on-call integration.
3. Add rolling-window SLO/error-budget burn-rate calculations and maintenance-window handling.
4. Add operator RBAC, OIDC/OAuth2, TLS, secrets management and tamper-evident audit.
5. Evaluate anomaly precision/recall on approved historical operational telemetry and conduct load/security testing.
6. Consider an AI-assisted incident summarizer only after evidence evaluation, data minimization, red-team testing and explicit human approval.
