# Project 48 — Integrated Observability-to-Incident Intelligence Pipeline

Project 48 connects three previously separate portfolio components through an end-to-end synthetic workflow:

1. **Project 45** assesses structured service telemetry and derives operational signals.
2. **Project 46** receives the telemetry through its actual FastAPI ASGI endpoint, applies idempotent ingestion and persists incidents.
3. **Project 47** analyzes the persisted incident records and returns evidence-linked investigation hypotheses and human-review recommendations.

## Run

```bash
uvicorn project_48_integrated_incident_pipeline.api:app --host 127.0.0.1 --port 8048
```

Submit a JSON body containing an `events` array to `POST /v1/pipeline` and include an `Idempotency-Key` header. Event schema: `service`, `status_code`, `latency_ms`, `timestamp`, and optional `correlation_id`. The service rejects undeclared fields.

## Validation

```bash
python -m pytest -q project_48_integrated_incident_pipeline/tests
```

Tests exercise the Project 46 HTTP API boundary, incident persistence, Project 47 analysis, provenance links, idempotent replay, required idempotency keys, schema enforcement and rejection of patient/free-text fields.

## Evidence and limitations

All test records are synthetic. The integration calls Project 46 in-process through ASGI HTTP; it does not require a public endpoint or external service exposure. Project 45 assessment is run locally in the pipeline, then Project 46 independently assesses the same event batch as part of ingestion. Project 47 only analyzes persisted incidents matching the current service/signal set.

This is not a production deployment. It has no external authentication, TLS, distributed tracing, durable production database, multi-instance concurrency validation, live telemetry connector, SIEM/paging integration, causal inference, LLM reasoning, automatic remediation or clinical decision support. The signal-to-incident mapping is provenance linkage, not proof of a shared root cause. Human operators must independently validate all evidence and authorize any operational action. Never submit patient data or clinical records.

## Vacancy relevance

Demonstrates integration architecture, Python/FastAPI engineering, API contract validation, idempotent data ingestion, persistence, observability, incident workflows, test automation, operational governance and human-in-the-loop safety. It does not establish production deployment or clinical-system integration experience.
