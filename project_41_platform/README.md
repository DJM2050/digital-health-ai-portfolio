# Project 41 — Digital Health Platform Integration Gateway

**Status:** Runnable synthetic reference service. Not production-ready and not connected to any live health information system.

## Purpose

Provide a thin, testable platform boundary across the existing Project 35/37/39 portfolio capabilities. It demonstrates:

- Bearer-token authentication with role-based authorization.
- Reuse of Project 37's narrow FHIR, HL7 v2, DHIS2 and simulated eCHIS validators.
- Request correlation IDs and basic HTTP request/latency metrics.
- Structured audit events that deliberately exclude request payloads, patient identifiers and credentials.
- Liveness/readiness endpoints and a Prometheus-text metrics endpoint.
- Fail-closed behavior when token configuration is absent.

## Run

From the repository root:

```bash
export PLATFORM_TOKENS='{"demo-integration-token":"integration_engineer","demo-admin-token":"platform_admin","demo-auditor-token":"auditor","demo-reader-token":"read_only"}'
export PLATFORM_AUDIT_DATABASE_PATH=./project41-audit.sqlite3
uvicorn project_41_platform.main:app --reload --port 8002
```

Use the bearer token in the Authorization header. API docs are available at `/docs`.

## Endpoints

| Endpoint | Role | Purpose |
|---|---|---|
| `GET /health/live` | Public | Process liveness |
| `GET /health/ready` | Public | Readiness; fails if no token configuration |
| `POST /v1/fhir/validate` | integration_engineer, platform_admin | Lightweight FHIR R4 shape checks |
| `POST /v1/hl7v2/parse` | integration_engineer, platform_admin | Narrow synthetic HL7 v2 parsing |
| `POST /v1/dhis2/validate` | integration_engineer, platform_admin | DHIS2 payload-shape checks |
| `POST /v1/echis/validate` | integration_engineer, platform_admin | Locally simulated eCHIS contract |
| `GET /v1/audit/events` | platform_admin, auditor | Recent SQLite audit events |
| `GET /metrics` | platform_admin, auditor, read_only | Basic Prometheus-text request counters and latency |

## Test

```bash
python -m pytest -q project_41_platform/tests
```

## Security and production gaps

This is a portfolio demonstration, not a production identity or integration gateway.

- Standalone tokens can be injected with `create_app(token_roles_config=...)` or loaded from a JSON environment variable for the demo. There is no OIDC/OAuth2 provider, JWT signature verification, token expiry, rotation or revocation.
- Audit metadata is stored in SQLite when `PLATFORM_AUDIT_DATABASE_PATH` points to a persistent file. The default in-memory mode is process-local. SQLite is not tamper-evident, immutable or a substitute for a centralized SIEM/WORM audit service. Metrics remain process-local.
- The service has no TLS termination, secrets manager, rate limiting, WAF, SIEM integration, distributed tracing or persistent service-level telemetry.
- The existing Project 37 validators remain intentionally lightweight; no official FHIR profile validation, complete HL7 mapping, authenticated DHIS2 exchange or official eCHIS contract is implemented.
- No patient-level data, real credentials or production endpoint should be used.
- Production implementation requires approved interface specifications, identity integration, privacy/security threat modelling, key management, durable audit, clinical/programme governance, conformance testing and operational ownership.

## Vacancy relevance

Project 41 consolidates API engineering, integration architecture, access control, auditability, observability, interoperability and test automation into a single runnable service. It complements the Android offline-first demonstration in Project 36 and the AI/data/governance evidence pipeline in Projects 35, 38, 39 and 40.
