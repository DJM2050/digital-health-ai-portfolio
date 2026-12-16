# Project 51 — End-to-End Digital Health Platform Workflow

Project 51 demonstrates an integrated synthetic workflow across existing service APIs rather than disconnected unit demonstrations.

## Execution sequence

1. Project 41 validates the FHIR resource through its authenticated gateway API and records payload-free audit metadata before any durable write.
2. Project 42 receives a synthetic offline-first Android-compatible sync envelope and persists it using idempotent ingestion.
3. Project 48 executes Project 45 observability → Project 46 incident control plane → Project 47 incident intelligence.
4. Project 49 computes programme scorecard analytics.
5. Project 50 consolidates generated AI/data/model/governance evidence with live-run synthetic incident and programme outputs into an executive review report.

Project 51 uses in-process ASGI HTTP transports. It exercises real FastAPI request/response boundaries without public endpoints or external accounts. The workflow supports injected dependency applications for deterministic failure tests and bounded per-service timeouts. Each workflow receives one correlation ID that is propagated to Project 41 and the Project 42, 48 and 49 request boundaries and returned to the caller as `X-Request-ID`.

## Security and API contract

- `POST /v1/workflows/execute` requires a bearer token configured through `PROJECT51_WORKFLOW_API_TOKEN`. If the secret is absent, the endpoint fails closed with HTTP 503; missing or incorrect credentials receive HTTP 401.
- The workflow rejects unknown fields, nested identifying-field names, empty batches, and telemetry/programme batches above their documented limits.
- Project 42 retains idempotent ingestion and optimistic concurrency; a changed request for an existing offline record surfaces HTTP 409 rather than silently overwriting it.
- The request fingerprint is canonical JSON SHA-256 and is used to derive stable downstream idempotency keys.
- Project 41 is instantiated with an explicit per-instance integration identity; Project 51 no longer mutates `PLATFORM_TOKENS` or relies on the standalone gateway environment configuration.
- Project 41 audit events are stored in SQLite without request payloads, patient fields or credentials. Set `PROJECT51_GATEWAY_AUDIT_DATABASE_PATH` to a persistent volume path; the container Compose configuration uses `/data/project51-gateway-audit.sqlite3`.
- The local container port is bound to loopback. Use a managed secret store, TLS termination, OIDC/JWT validation, rate limiting, request-body limits, durable audit and external security testing before any deployment beyond a local demonstration.

## Run tests

    python -m pytest -q project_51_end_to_end_workflow/tests

## Run locally

From the repository root:

    pip install -r requirements.txt
    export PROJECT51_WORKFLOW_API_TOKEN='replace-with-a-long-random-local-secret'
    uvicorn project_51_end_to_end_workflow.pipeline:app --host 127.0.0.1 --port 8051

In another terminal:

    curl -sS -X POST http://127.0.0.1:8051/v1/workflows/execute \
      -H "Authorization: Bearer $PROJECT51_WORKFLOW_API_TOKEN" \
      -H "Content-Type: application/json" \
      --data-binary @project_51_end_to_end_workflow/examples/synthetic-workflow.json

## Container deployment

    export PROJECT51_WORKFLOW_API_TOKEN='replace-with-a-long-random-local-secret'
    docker compose -f compose.project51.yml up --build -d
    curl http://127.0.0.1:8051/health
    curl -X POST http://127.0.0.1:8051/v1/workflows/execute \
      -H "Authorization: Bearer $PROJECT51_WORKFLOW_API_TOKEN" \
      -H "Content-Type: application/json" \
      --data-binary @project_51_end_to_end_workflow/examples/synthetic-workflow.json
    docker compose -f compose.project51.yml down

The container runs as a non-root user, persists its synthetic sync database and Project 41 audit database in a named volume, and binds the host port to loopback only. CI builds the image and submits a synthetic request through the running container's HTTP endpoint. Never use a demonstration secret or this local stack in production.

## Guardrails and limits

Synthetic data only. No real patient information, live DHIS2/eCHIS connection, production identity provider, clinical workflow, production telemetry, official facility indicator feed or field deployment is used. FHIR validation is lightweight structural validation, not full profile validation. Operational signals are not causal proof. Incident hypotheses require human investigation. No clinical decision, model release, automated remediation or funding decision is authorized. Project 50 AI/data/model evidence inputs are explicitly supplied as evidence objects; Project 51 does not fabricate missing evaluation metrics. Human review remains mandatory.

## Failure handling and recovery

- Project 41 interoperability validation and sensitive-field preflight run before the first durable Project 42 sync write. Invalid FHIR or rejected identity fields therefore cannot leave an accepted sync record behind.
- Each downstream ASGI call has a configurable timeout (`service_timeout_seconds`, default 5 seconds). Connection/timeout failures and downstream HTTP 5xx responses produce an explicit failure response with the failed stage, completed stages, correlation ID, trace and retryability classification.
- A downstream failure is never represented as workflow success. A failure after Project 42 commits is reported as `partial_failure`; callers can see exactly which stages completed.
- The same canonical request fingerprint derives stable Project 42 and Project 48 idempotency keys. Retrying the identical request after a transient downstream failure replays the accepted Project 42 result instead of creating a second sync write. A changed request remains subject to Project 42 conflict protection.
- Project 41 validation and Project 49 scorecard calculation are read/validation operations; Project 48 ingestion uses its idempotency contract. The orchestrator does not retry requests automatically: callers receive explicit retry guidance and retain control over backoff and retry limits.
- Injected ASGI dependencies allow deterministic outage tests without public endpoints, external accounts or real health-system dependencies. `/health` reports process liveness; `/ready` reports required authentication configuration only. Neither endpoint claims external system health.

### Resilience verification matrix

| Scenario | Expected behavior |
|---|---|
| Invalid FHIR / sensitive input | Reject before Project 42 durable write |
| Project 41 unavailable | Fail closed; no sync write |
| Project 48 unavailable after sync | Explicit partial failure; preserve completed-stage trace |
| Retry after transient Project 48 outage | Stable idempotency key; Project 42 replay, no duplicate sync record |
| Changed payload for same offline record | HTTP 409 conflict; no silent overwrite |
| Missing workflow secret | Readiness false; execute endpoint returns HTTP 503 |

These controls improve deterministic recovery in this in-process reference architecture. They do not provide distributed transactions, a durable workflow orchestrator, cross-service atomic rollback, automatic retries, a circuit breaker, or production-grade distributed tracing. A Project 42 write may remain committed when a later service fails; the explicit partial-failure trace and idempotent replay are the recovery mechanism demonstrated here.


## Durable execution ledger and run inspection

Project 51 maintains a payload-free SQLite workflow journal. Configure `PROJECT51_WORKFLOW_DATABASE_PATH` to a persistent writable path; the Compose stack stores it at `/data/project51-workflow-ledger.sqlite3` in the named data volume.

- Every execution is bound to its correlation/run ID and a canonical request fingerprint.
- Reusing a run ID with a different request is rejected with HTTP 409.
- Each attempt has an ordered stage history: workflow start, completed stages, and a failed stage where applicable. A retry increments the attempt number; the lookup endpoint returns the latest attempt while retaining earlier attempts in the database.
- `GET /v1/workflows/{run_id}` requires the same workflow bearer token and returns run status, attempt number, timestamps and the latest stage trace.
- The ledger stores only stage names, service identifiers, status codes, retryability and a small allowlist of non-sensitive result metadata. Request bodies, FHIR resources, telemetry payloads, credentials and executive evidence are not persisted.
- Reconstructing the app with the same ledger path preserves run history. Re-executing the same request and run ID replays downstream idempotent operations; the orchestration re-runs stages to reconstruct results rather than claiming to resume at an arbitrary instruction pointer.

The ledger is an operational execution journal, not a distributed transaction coordinator. SQLite is suitable for this single-instance reference deployment only. Multi-replica coordination, encryption/key management, retention/erasure policy, tamper-evident audit, database backup/restore, and production access controls require separate design and validation.

### Inspect a run

```bash
curl -sS http://127.0.0.1:8051/v1/workflows/<RUN_ID> \
  -H "Authorization: Bearer $PROJECT51_WORKFLOW_API_TOKEN"
```


## Tamper-evident workflow event history

The durable ledger now chains every event for a run with SHA-256. Each event includes the prior event hash, its run/attempt/stage identity, status fields, allowlisted metadata and timestamp in a canonical representation. SQLite triggers reject ordinary event updates and deletes. The authenticated `GET /v1/workflows/{run_id}/integrity` endpoint recomputes the chain and reports event count, head hash and the first invalid event ID when a mismatch is detected.

CI verifies three cases: a valid chain after successful execution, rejection of direct row mutation by append-only triggers, and detection of an out-of-band edit after deliberately removing a trigger in a test fixture. The chain remains valid across repeated attempts of the same workflow run.

**Security boundary:** a hash chain makes accidental or partial database alteration detectable; it is not immutable storage. A privileged actor able to rewrite the database can potentially rewrite the full chain. Production audit assurance still requires an externally protected hash anchor or signature, separate write/read identities, centralized off-host retention, key management, monitored access and tested backup/restore. Do not describe this SQLite implementation as WORM storage or a certified audit system.


## Backup, restore and schema migration

The ledger exposes `WorkflowLedger.backup_to(destination_path)`, which uses SQLite's online backup API to create a consistent file copy and then verifies every copied run's hash chain. The backup operation fails if the source is in-memory, the destination equals the source, or post-copy integrity verification fails. A restored file can be opened with `WorkflowLedger(backup_path)` and inspected using the same authenticated run lookup after configuring the application to use that path.

Example local maintenance operation:

```python
from project_51_end_to_end_workflow.ledger import WorkflowLedger

ledger = WorkflowLedger("/data/project51-workflow-ledger.sqlite3")
result = ledger.backup_to("/secure-backup/project51-workflow-ledger.sqlite3")
assert result["valid"]
print(result)
```

CI tests backup/restore of a completed workflow, verifies restored run and event history, and migrates a pre-hash-chain schema to a verifiable chain. This is a code-level backup test, not a production backup schedule or disaster-recovery certification. Production still requires encrypted off-host backups, access separation, retention controls, periodic restore drills, RPO/RTO targets and independent integrity anchors.
