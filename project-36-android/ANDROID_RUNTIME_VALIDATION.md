# Project 36 — Android Runtime and Offline-Sync Validation Plan

## Purpose

This plan defines the runtime evidence required before Project 36 can be described as an end-to-end validated offline-first Android workflow. It complements the existing JVM unit tests and Project 42 FastAPI contract tests.

**Scope:** synthetic demonstration records only. Do not enter real patient information, credentials, facility identifiers, or production endpoints.

## Current verified evidence

**Portfolio status:** implementation milestone closed for demonstration; Android runtime acceptance remains deferred. This is a deliberate evidence boundary, not a claim that emulator tests passed.

- Android Gradle unit-test task completed successfully in GitHub Actions.
- The debug APK is not yet considered verified for this revision: APK assembly and artifact upload must complete successfully in the current Android CI run before a downloadable build is reported.
- Project 42 FastAPI tests accept the Android envelope, enforce bearer authentication, reject malformed JSON payloads, and verify exact idempotent replay.
- Android client and server contract are documented in `SYNC_CONTRACT.md`.
- Android instrumentation tests cover Room record/outbox persistence and an end-to-end WorkManager submission to Project 42. The live-sync test now independently queries the authenticated server version endpoint after the Android client reports success. These tests remain unverified until the bounded API 35 emulator workflow completes successfully.

These checks do not prove that an installed app can complete a sync against a running Project 42 service or survive an operating-system force-stop/reboot. Keep the runtime acceptance gate open; the portfolio implementation milestone itself is closed.

## Runtime validation matrix

The API 35 emulator test covers a subset of RT-03, RT-04 and RT-14 at the database layer. It does not simulate airplane mode, process death, device reboot, network requests or server-side acknowledgement. The remaining scenarios must be executed separately and evidenced individually.

| ID | Scenario | Procedure | Expected result | Evidence to retain |
|---|---|---|---|---|
| RT-01 | First launch without token | Install clean APK; launch without saving a token; queue one synthetic record; request sync | Sync reports token-not-configured; local record and outbox remain intact; no credential is logged | Screen capture, app log with secrets redacted, local DB assertions |
| RT-02 | Save and recover token | Save a synthetic bearer token; force-stop and relaunch app | Token can be decrypted and used; plaintext token is absent from app preferences and logs | Encrypted preference inspection, Keystore alias check, redacted log |
| RT-03 | Offline capture | Disable network; create multiple synthetic records | Records persist locally; each has one stable idempotency key and pending outbox entry | DB snapshot before/after process restart |
| RT-04 | Process death | Queue records while offline; force-stop app; relaunch | Pending records and outbox entries survive; no duplicate local record is created | Before/after DB comparison |
| RT-05 | Reconnect and drain | Restore network and trigger sync | Each pending record is submitted; accepted records transition to synced and leave the outbox | Server response IDs, client DB state, server DB version |
| RT-06 | Duplicate replay | Replay the same request with the same idempotency key | Server returns replay response; no second version or duplicate record is created | API response pair and server DB query |
| RT-07 | Changed payload with reused key | Submit changed content with an already-used key | Server returns HTTP 409; client does not mark the record synced | Response, outbox state, server DB query |
| RT-08 | Server unavailable | Queue a record; stop the service or use an unreachable test endpoint; trigger sync | Record remains pending and retry policy is observable; no data loss | Worker result, WorkManager state, DB snapshot |
| RT-09 | Authentication failure | Use an invalid or revoked synthetic token | Server returns HTTP 401; client does not mark record synced; error is actionable | Redacted response and client state |
| RT-10 | Conflict handling | Submit a record whose server version is not the expected version | HTTP 409 is surfaced; no silent last-write-wins overwrite occurs | Conflict response and unchanged server payload |
| RT-11 | Multiple records during active sync | Queue a second record while the first worker is running | Both records are eventually processed once; unique work scheduling does not strand the second record | WorkManager history and server receipts |
| RT-12 | Device reboot | Queue records, reboot emulator/device, unlock, then reconnect | Persisted records remain available and eligible for a deliberate resync trigger | DB snapshot and worker history |
| RT-13 | Data migration | Install prior schema, seed synthetic records, upgrade APK | Room migration preserves records and outbox entries without destructive fallback | Migration test output and DB assertions |
| RT-14 | Payload confidentiality | Inspect app-private preferences, database and logs | Payload is encrypted as designed; no token or payload is emitted to logs; metadata exposure is documented | Redacted forensic inspection report |

## Execution prerequisites

1. Use a disposable Android emulator or dedicated test device with API 26 or later.
2. Run Project 42 locally or in an isolated test environment with a synthetic token and disposable SQLite database.
3. Configure the app with the test service URL. Do not embed a production URL or long-lived secret in the APK.
4. Use only synthetic records and facility codes.
5. Capture test output, app version, emulator/API level, service commit, and test date.

## Release-gate criteria

A runtime validation run may be marked **passed** only when:

- RT-01 through RT-11 pass, with RT-08 and RT-09 demonstrating safe failure behavior.
- No pending outbox record is lost across offline capture, process death, or reconnect.
- Duplicate submissions do not create duplicate server versions.
- Conflicts are explicit and never silently overwritten.
- No token or synthetic payload is exposed in logs.
- Evidence is retained and linked from the project README.

RT-12 through RT-14 are additional hardening gates before any field pilot. Passing this plan still does not establish clinical safety, regulatory compliance, production security, or MoH/eCHIS/DHIS2 integration.

## Known implementation constraints to resolve

- The Android compatibility endpoint currently sets `expected_version=0`; it supports new-record submission and exact replay, not updating an existing record. A future update contract must persist the server version locally and send it on update.
- A missing token currently ends the current worker attempt with a failure result. A user action or explicit scheduling policy must enqueue sync again after token configuration.
- The demo token store is not an OIDC/OAuth2 implementation and has no refresh, expiry, revocation, or user/device authorization lifecycle.
- Conflict detection exists, but there is no conflict-resolution workflow for a field worker or supervisor.
- The automated Android workflow runs two API 34 emulator instrumentation tests, including WorkManager/network/server integration, with a 10-minute emulator boot limit, an 8-minute instrumentation command limit and an 18-minute job limit. The suite remains unverified until a successful GitHub Actions emulator run completes.

## Reporting template

For every runtime test, record:

- Test ID and scenario
- APK version and Git commit
- Emulator/device model and Android API level
- Sync service commit and configuration (never record the token)
- Expected result
- Actual result: PASS / FAIL / BLOCKED / NOT RUN
- Evidence location
- Defect or follow-up reference

Never report NOT RUN or BLOCKED as PASS.
