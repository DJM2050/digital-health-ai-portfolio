# Project 02 — HEW Task & Encounter Workflow Engine

**Status:** Implemented reference service; repository CI passed, including lifecycle, API, idempotency, concurrency and persistence tests. **Data mode:** synthetic only.

## Purpose
A small, executable domain service for task lifecycle management in a low-connectivity community-health workflow. It demonstrates controlled state transitions, save/resume, optimistic concurrency, idempotent transition replay, metadata-only audit history and a versioned HTTP interface. It is not a clinical protocol, official HEW workflow specification or production eCHIS implementation.

## Lifecycle and role boundaries

```text
assigned -> in_progress <-> saved -> submitted -> accepted
                                      |             
                                      +-> rejected -> in_progress
                                      +-> needs_review -> accepted / rejected
```

- **Field worker:** start assigned work, save/resume a draft, submit, and reopen a rejected task.
- **Supervisor:** accept, reject or request review for submitted work; resolve a review outcome.
- **Concurrency:** every transition carries an expected version; stale updates return HTTP 409.
- **Idempotency:** each transition carries a stable `Idempotency-Key`; replay does not create a second audit event.
- **Audit:** SQLite stores actor, role, state change, version and timestamp, never the task payload.
- **Persistence:** SQLite survives service/engine restart for this single-node demonstration.

## Run locally

Requires Python 3.11 and the repository's pinned dependencies.

```bash
pip install -r requirements.txt
uvicorn project_02_hew_task_workflow.api:app --reload --port 8002
```

Create a fictional task:

```bash
curl -X POST http://127.0.0.1:8002/v1/tasks -H "Content-Type: application/json" -d '{"task_type":"community_visit","facility_code":"FIC-001","assigned_to":"hew-demo-01","actor_id":"supervisor-demo","payload":{"fictional":true,"visit_reason":"routine_follow_up"}}'
```

Transition it using the returned `task_id`:

```bash
curl -X POST http://127.0.0.1:8002/v1/tasks/TASK_ID/transitions -H "Content-Type: application/json" -H "Idempotency-Key: demo-event-0001" -d '{"target":"in_progress","actor_id":"hew-demo-01","actor_role":"field_worker","expected_version":1}'
```

Inspect `GET /v1/tasks/{task_id}` and `GET /v1/tasks/{task_id}/audit`. OpenAPI documentation is available at `/docs` when running locally.

## Tests

```bash
python -m pytest -q project_02_hew_task_workflow/tests
```

The suite covers the complete lifecycle, role escalation denial, invalid transitions, stale-version conflict, idempotent replay, SQLite restart persistence, API behavior and audit payload exclusion.

## Integration boundaries

- **Project 36:** the Android app remains the offline capture/outbox client. Project 02 is the task lifecycle domain service; emulator-based client verification remains pending.
- **Project 42:** remains the server-side sync ingestion service. Project 02 does not replace its idempotent encounter ingestion contract. A future adapter can map accepted sync events into task workflow events after contract and authorization review.
- **Projects 37/14:** interoperability mapping and external contracts remain separate concerns.

## Security, privacy and clinical limitations

This demonstration has no authentication or user directory; actor IDs and roles are supplied by the caller and are **not trusted authorization**. Do not expose it to a network or use real health data. It does not implement OIDC, TLS, tenant isolation, encryption-at-rest key management, retention/deletion controls, clinical validation, terminology services, DHIS2/eCHIS connectivity, offline mobile integration or production monitoring. SQLite is a single-node demo store. Production use requires threat modelling, privacy impact assessment, identity-backed authorization, security testing, clinical/programme approval, field usability testing and disaster-recovery validation.
