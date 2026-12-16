# Project 36 — Android / Project 42 Synchronization Contract

This is the implemented synthetic portfolio contract between the Android outbox and Project 42. It is not an official eCHIS, DHIS2, FHIR or Last Mile Health API.

## Endpoint

`POST /api/v1/encounters`

Headers:
- `Content-Type: application/json`
- `Authorization: Bearer <short-lived demo token>`
- `Idempotency-Key: <stable outbox UUID>`

Request body (the Android client serializes the locally encrypted payload after decrypting it in memory for transmission):

```json
{
  "id": "client-generated-encounter-uuid",
  "schemaVersion": 1,
  "workflowType": "HOME_VISIT",
  "facilityCode": "DEMO_FACILITY_01",
  "capturedAtEpochMs": 1765000000000,
  "payload": "{\\"visitType\\":\\"routine_follow_up\\",\\"clientReference\\":\\"SYNTHETIC-001\\"}"
}
```

The `id` is the stable encounter identifier. The `Idempotency-Key` header is a separate UUID generated when the local outbox entry is created and remains unchanged across retries. They must not be conflated. The `payload` field is a JSON-encoded object string. Project 42 validates that it parses to an object before storing it. Facility codes in this demo must be opaque synthetic codes.

## Response semantics

| Status | Meaning | Android client behavior |
|---|---|---|
| 201 | Accepted or exact idempotent replay | Mark synced and remove outbox item |
| 409 | Idempotency key reused with different content or version conflict | Mark conflict; preserve local record |
| 400/401/403/422 | Validation or authorization failure | Mark failed for operator review |
| 429/5xx | Transient/rate-limited | Keep pending and retry |
| Timeout | Outcome unknown | Retry using the same idempotency key |

Project 42 returns a JSON response containing `id`, `version`, `status` and `replayed`. A replay does not create a second server-side record version.

## Authentication

The Android demonstration stores the short-lived demo bearer token encrypted using a separate Android Keystore AES-GCM key. The token is not stored in BuildConfig or written to logs. Configure a controlled test token in the app before synchronization. Project 42 reads the expected token from `SYNC_API_TOKEN`.

This is not an identity architecture. Production must use OIDC/OAuth2, short-lived access tokens, refresh/revocation controls, TLS, managed secrets and device/user authorization. Never commit real tokens.

## Idempotency and conflict policy

- Each local encounter has a stable encounter UUID.
- Each outbox submission has a separate stable idempotency UUID.
- Retries reuse the same idempotency UUID; they do not generate a new one.
- Project 42 stores the accepted record and idempotency receipt atomically.
- The same key and same request return the original result without a duplicate write.
- The same key with different content returns HTTP 409.
- Health/programme records must not use last-write-wins by default. Preserve the local copy and route ambiguous conflicts to authorized review.
- The Android adapter currently submits new records with expected server version zero. Updating an existing server record is not yet implemented in the Android client.

## Test coverage

Project 42 includes server-side contract tests for Android payload acceptance, exact replay, invalid payload rejection and missing authorization. Project 36 includes JVM state-transition tests and an Android instrumentation test that verifies encrypted payload persistence and outbox recovery after closing and reopening the Room database on an emulator. GitHub Actions runs this instrumentation test on an Android API 35 emulator.

The emulator test does not yet simulate full WorkManager network transitions, force-stop/reboot behavior, a live Project 42 server, token expiry or UI conflict resolution. Those remain separate validation gates.

Synthetic data only. No patient data, real credentials or production endpoints.
