# Project 45 — AI-Powered Digital Health Operations & Observability

A runnable synthetic-data operations assurance service for digital-health platform teams. It evaluates API and synchronization service telemetry, calculates service-level indicators, detects threshold and latency-tail signals, groups them into triage incidents, and emits a human-review decision.

## Capabilities
- Per-service availability, HTTP 5xx error rate, p50/p95 latency and configurable SLO thresholds.
- Latency-tail anomaly signal using an explainable median-relative rule.
- Severity-based incident grouping with investigation guidance.
- Read-only FastAPI endpoints and reproducible JSON evidence generation.
- Privacy-by-contract: operational metadata only; patient identifiers and request payload fields are rejected.
- Human-in-the-loop control: remediation is never automatically authorized.

## Run locally
Install the repository requirements, then run: python -m project_45_observability.run
Start the API with: uvicorn project_45_observability.api:app --host 127.0.0.1 --port 8045

Endpoints: GET /health, GET /v1/demo/assessment, POST /v1/assessment. The POST body contains an events array with service, status_code, latency_ms and timestamp fields.

## Validation
Run python -m pytest -q project_45_observability/tests. CI generates project_45_observability/output/assessment.json as a synthetic evidence artifact.

## Evidence boundary
This is a reference implementation over deterministic synthetic events, not live OpenTelemetry ingestion, a production monitoring system, an AI root-cause model or a validated predictive anomaly detector. The anomaly rule is deterministic; it does not use an LLM and does not claim AI root-cause analysis. No Prometheus scrape integration, distributed trace backend, paging integration, durable incident database, identity provider, TLS configuration, alert suppression or production SLO history is included. SLO calculations apply only to the supplied observation window, not a monthly report. It does not access EPHI, MoH, eCHIS, DHIS2, Last Mile Health or real patient systems. Synthetic incidents are triage examples, not confirmed outages. Remediation requires human authorization.

## Vacancy relevance
Demonstrates operational ownership patterns relevant to reliable digital-health products: observability design, API and sync reliability, SLOs, incident triage, privacy boundaries, evidence generation, test automation and controlled remediation. It does not prove prior production deployment or incident-management outcomes.
