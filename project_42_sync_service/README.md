# Project 42 — Offline Sync Ingestion Service

A runnable, synthetic-only server-side synchronization service designed to close the integration gap between Project 36's Android offline outbox and the digital-health platform gateway.

## Capabilities

- Durable SQLite storage for synthetic encounter records, idempotency receipts and audit metadata.
- Atomic writes using SQLite transactions and `BEGIN IMMEDIATE`.
- Idempotent replay: the same key and same request return the original accepted result without creating a second version.
- Idempotency-key misuse protection: same key with a different request returns HTTP 409.
- Optimistic concurrency: clients submit `expected_version`; stale updates receive an explicit HTTP 409 conflict.
- Bearer-token authentication with fail-closed behavior when no token is configured.
- Request correlation IDs and audit records that deliberately exclude payloads and credentials.
- Health endpoint and version lookup endpoint for integration tests.

## Run locally

```bash
export SYNC_API_TOKEN='replace-with-a-local-demo-token'
export SYNC_DATABASE_PATH='./runtime/project42-sync.sqlite3'
pip install -r requirements.txt
uvicorn project_42_sync_service.main:app --reload --port 8003
```

Submit only fictional data:

```bash
curl -X POST http://127.0.0.1:8003/v1/sync/encounters \
  -H 'Authorization: Bearer replace-with-a-local-demo-token' \
  -H 'Idempotency-Key: demo-sync-0001' \
  -H 'Content-Type: application/json' \
  -d '{"record_id":"fictional-record-001","expected_version":0,"payload":{"workflow":"synthetic-community-visit","status":"completed"}}'
```

## Test

```bash
python -m pytest -q project_42_sync_service/tests
```

## Project 36 client contract

The Android client should send:
- `record_id`: stable client-generated UUID for the synthetic record.
- `expected_version`: last server version known by the client (0 for a new record).
- `payload`: workflow data.
- `Idempotency-Key`: stable UUID retained in the Android outbox until a terminal server response.
- `Authorization: Bearer ...`: short-lived production token supplied by a real identity provider (not implemented here).

A successful 200 response means the server accepted the record or replayed a previously accepted request. HTTP 409 requires the client to preserve its local copy and surface a conflict for human resolution. It must not silently overwrite the server copy. Network failures and 5xx responses should remain retryable.

## Security and production limitations

This is an engineering demonstration, not a production health service. It uses a static environment token, SQLite, a single-process service model and synthetic records. It does not implement OIDC/OAuth2, token expiry/rotation, TLS termination, managed secrets, tenant isolation, encryption-at-rest key management, a durable enterprise message broker, distributed locking, retention controls, backup/restore, SIEM integration, clinical terminology validation or real DHIS2/eCHIS/MoH connectivity. SQLite WAL is not a substitute for a managed production database in a horizontally scaled deployment.

No patient information, real credentials or production endpoints may be used. No clinical decision support is provided. Production deployment requires security review, privacy impact assessment, interoperability conformance testing, disaster-recovery testing, operational SLOs and clinical/programme governance approval.


## Project 36 Android compatibility

The service also exposes `POST /api/v1/encounters`, matching the Android outbox envelope documented in [Project 36 SYNC_CONTRACT.md](../project-36-android/SYNC_CONTRACT.md). It requires the same bearer token and an `Idempotency-Key` header. The adapter validates the Android payload string as a JSON object and maps it into the durable record store. Exact replays return the original accepted result; key reuse with changed content returns HTTP 409.

The Android client stores a short-lived demonstration token encrypted using Android Keystore. For local testing, configure the same token in `SYNC_API_TOKEN` on the server and in the app's demo token field. Do not use a real credential or production endpoint.

Server-side contract tests cover Android envelope acceptance, idempotent replay, invalid payloads and missing authentication. Android CI separately compiles the app and runs JVM unit tests. Full emulator-based network/offline/process-death testing is not yet complete.
