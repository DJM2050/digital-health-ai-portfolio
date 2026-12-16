# Project 09 — Android Device Trust & Secure Session Lifecycle

**Status:** Implemented synthetic reference service; CI validation pending. **Data mode:** synthetic only.

## Purpose
Demonstrate a device-bound trust lifecycle for low-connectivity frontline mobile applications: enrollment, externally verified attestation boundary, session issuance, refresh-token rotation, replay detection, logout, lost-device revocation and key rotation.

## Implemented controls
- Device enrollment binds a synthetic actor, platform, app version and SHA-256 public-key thumbprint.
- New devices start in `pending`; session issuance is denied until an attestation verifier approves the device.
- Attestation is deliberately an internal service method, not a public HTTP endpoint. A production adapter must verify platform attestation evidence, certificate chains, nonce freshness, app identity and device integrity before calling it.
- Access and refresh tokens are opaque random values. Only SHA-256 token digests are retained by the in-memory service.
- Refresh rotation is one-time. Reuse of a previously rotated refresh token revokes the session.
- Logout, lost-device reporting and key rotation invalidate active sessions.
- Key rotation returns the device to pending status and requires fresh attestation.

## Run

```bash
pip install -r requirements.txt
uvicorn project_09_device_trust.api:app --host 127.0.0.1 --port 8009
python -m pytest -q project_09_device_trust/tests
```

API endpoints:
- `POST /v1/devices` — enroll a device.
- `GET /v1/devices/{device_id}` — inspect non-secret device state.
- `POST /v1/sessions` — issue a session only for a trusted device.
- `POST /v1/sessions/refresh` — rotate refresh/access tokens.
- `POST /v1/sessions/{session_id}/logout` — revoke a session.
- `POST /v1/devices/{device_id}/lost` — mark a device lost and revoke its active sessions.
- `GET /v1/sessions/{session_id}` — inspect non-secret session metadata.

## Important security boundaries
This is a reference implementation, not a production identity or mobile device management system. State is in process memory and is lost on restart. The service does not implement OIDC/OAuth authorization server semantics, TLS, hardware-backed keystore integration, Android Play Integrity or Apple App Attest verification, certificate pinning, secure enclave operations, device management, persistent revocation distribution, rate limiting, multi-tenant isolation or audit persistence.

The attestation result and old-key proof are trust-adapter inputs in the Python service; they are not cryptographically established by this demo. The HTTP API intentionally exposes no attestation approval shortcut. A production deployment must connect a separately authenticated verifier, use platform-specific challenge-response attestation, protect keys in hardware-backed storage, persist token-family revocation, and perform independent penetration testing.

Only synthetic identifiers and test keys are used. Do not use real patient data or expose this demo publicly.

## Tests
Tests cover pending-device denial, failed attestation, actor/key binding, refresh rotation and replay revocation, logout, lost-device revocation, key rotation and the API's fail-closed attestation boundary.
