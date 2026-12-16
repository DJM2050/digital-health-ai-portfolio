# Project 47 — Evidence-Grounded Digital Health Incident Intelligence

A deterministic incident-analysis reference service that converts structured Project 46-style incident records into concise summaries, observed-signal evidence, investigation hypotheses and human-reviewed next steps.

## Capabilities
- Strict schema validation and rejection of undeclared fields.
- Signal-to-hypothesis mapping with explicit evidence references.
- Severity-aware ordering and service-level signal grouping.
- Explicit distinction between observed signals and unconfirmed causal hypotheses.
- Human-review recommendations; automated remediation is always disabled.
- FastAPI endpoint: `POST /v1/analyze`; health endpoint: `GET /health`.

## Run
From the repository root:

```bash
uvicorn project_47_incident_intelligence.api:app --host 127.0.0.1 --port 8047
python -m pytest -q project_47_incident_intelligence/tests
```

Example request:

```json
{"incidents":[{"incident_id":"INC-001","service":"sync-ingestion","severity":"high","signals":["elevated_5xx_rate","latency_slo_breach"],"status":"open"}]}
```

## Evidence boundary
This is a deterministic, synthetic-data demonstration—not an LLM, autonomous agent, production AIOps platform or validated root-cause-analysis system. It consumes structured incident records; it does not yet fetch live Project 46/45 APIs, ingest distributed traces, establish temporal causality, or verify deployments and dependencies. A hypothesis is an investigation prompt, not a finding. Service-level grouping is not causal correlation. No free-text operator notes or telemetry payloads are accepted. No patient data is permitted. No clinical decision support, paging, automatic remediation or production access is provided. Human operators must independently verify evidence and authorize any action.

## Vacancy relevance
Demonstrates incident-analysis design, API engineering, structured evidence traceability, service reliability workflows, defensive input validation, operational governance and human-in-the-loop controls. It does not establish production incident-management experience or clinical-system deployment.
