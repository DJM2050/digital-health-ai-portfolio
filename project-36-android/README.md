# Project 36 — Offline-First Community Health Worker Workflow
**Status: DEMONSTRATION IMPLEMENTED — runtime acceptance deferred.** The Android application, offline persistence, encrypted payload handling, durable outbox, retry worker and Project 42 sync contract are implemented. JVM tests and the debug APK build pass. Hosted emulator instrumentation is not yet verified, so this project is closed for portfolio demonstration at the implemented-code/build level—not certified as device-tested or field-ready. Synthetic data only.  
**Stack:** Kotlin, Android API 26+, Room, WorkManager, Android Keystore AES-GCM.

## Implemented
- Synthetic home-visit workflow capture.
- Offline Room persistence.
- AES-GCM payload encryption with non-exportable Android Keystore key.
- Transactional local record and durable outbox creation.
- Distinct stable encounter ID and idempotency UUID; retries reuse the same outbox key.
- Network-constrained WorkManager synchronization.
- Project 42-compatible JSON contract at `/api/v1/encounters`.
- Short-lived demo bearer token encrypted in app-private preferences using a separate Android Keystore AES-GCM key; token is not embedded in BuildConfig.
- HTTP 409 conflict state; no silent last-write-wins.
- Retry for network/transient server failures.
- Terminal 4xx failures are marked failed and removed from automatic retry.
- JVM unit tests for accepted, duplicate, conflict and retry state transitions.
- Android instrumentation tests cover encrypted payload/outbox persistence across Room database close/reopen and a WorkManager → Project 42 live synthetic sync with authenticated server-version receipt; execution is not yet verified; the workflow has been tightened with bounded emulator boot and instrumentation timeouts.

## Build and test

Requirements: JDK 17, Android SDK Platform 35, Gradle 8.9+.

```bash
gradle testDebugUnitTest
gradle connectedDebugAndroidTest
gradle assembleDebug
```

The default endpoint is deliberately `https://example.invalid`. Configure `SYNC_BASE_URL` to a controlled test service before network testing. See [SYNC_CONTRACT.md](SYNC_CONTRACT.md). The matching server implementation is [Project 42](../project_42_sync_service/README.md).

## Current limitations
- The implementation milestone is closed for portfolio demonstration. The updated CI still attempts the Room persistence and WorkManager-to-Project 42 HTTP instrumentation tests with bounded timeouts. Until that job passes, report Android runtime validation as deferred—not passed. Interrupted-network recovery, force-stop/reboot behavior and physical-device testing remain separate acceptance gates.
- No production identity provider, token refresh, expiry, revocation or device/user authorization.
- The Android adapter currently supports new-record submission and exact replay; updating an existing record using server versions is not implemented.
- Conflict is surfaced, not resolved; no supervisor queue.
- No periodic sync, content-pack download, localization or accessibility audit.
- Only payload fields are encrypted; Room metadata is not protected by SQLCipher.
- Device airplane-mode transitions, force-stop/reboot recovery, live API integration, migration, security and performance tests remain outstanding.
- English-only, one synthetic workflow; not field-ready.
- Not connected to EPHI, MoH, eCHIS, DHIS2 or Last Mile Health.
- Not a clinical tool; no diagnosis, triage, prescribing or patient-care decisions.

## Safety and privacy
Synthetic data only. Never enter patient names, phone numbers, national identifiers, real clinical notes or other personal data. Production use requires security, clinical governance, legal/data-controller approval and validated field testing.


## Completion gate

**Portfolio demonstration closure:** Project 36 is considered implemented at source/build/JVM-test level. **Runtime acceptance remains deferred** until a supported emulator passes both instrumentation tests: Room persistence/outbox recovery and WorkManager → Project 42 authenticated API synchronization with a server-version receipt. Do not describe it as device-tested, end-to-end runtime validated or field-ready until then. No public endpoint, production API or user-provided APK is required; the integration uses the repository's local synthetic service and test fixtures.
