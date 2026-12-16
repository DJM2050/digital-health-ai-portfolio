# Project 46 — Digital Health Platform Operations Control Plane

Project 46 connects Project 45's synthetic service assessment to a SQLite-backed incident lifecycle, alert deduplication, audit history, Prometheus-format metrics and a lightweight operator dashboard.

## Capabilities
- Batch telemetry intake assessed by Project 45.
- Idempotency keys prevent duplicate batch processing.
- Deterministic service/signal fingerprints deduplicate active alerts.
- SQLite persistence for incidents, versions, occurrence counts and audit events.
- Enforced open → acknowledged → resolved lifecycle; resolution requires a note.
- Optimistic concurrency returns HTTP 409 for stale updates.
- Read-only incident queue, audit history and metrics endpoints.
- Pydantic rejects undeclared fields, including patient identifiers and payloads.

## Run
Start from the repository root:
uvicorn project_46_control_plane.api:app --host 127.0.0.1 --port 8046

Open dashboard.html in a browser. Set PROJECT46_DB_PATH=project_46_control_plane/data/operations.db for persistence. Default in-memory storage is for tests and ephemeral demos.

Endpoints: GET /health; POST /v1/telemetry/batches; GET /v1/incidents; POST /v1/incidents/{id}/transitions; GET /v1/incidents/{id}/audit; GET /metrics.

## Validation
python -m pytest -q project_46_control_plane/tests

## Evidence boundary
Synthetic reference implementation only. It does not ingest live OpenTelemetry/Prometheus streams or connect to Project 41/42 live endpoints. No authenticated operator identity, RBAC, TLS, secrets management, multi-tenant isolation, distributed locking, production alert routing or automated remediation. SQLite is for local single-process demonstration, not horizontally scaled production. The dashboard is a local demo and must not be publicly exposed. No patient or clinical data is accepted. Incident signals are not confirmed root causes.
