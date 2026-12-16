# Project 17 — eCHIS Contract & Conformance Simulator

**Status:** Implemented versioned mock-contract simulator; repository CI passed (run 49816368167). **Data mode:** synthetic event payloads only.

## Purpose
Demonstrate contract-first integration engineering for an eCHIS-like event interface: explicit schema versions, strict payload validation, compatibility analysis, idempotent ingestion and invalid-event quarantine. This extends Project 37's single mock payload check into a versioned contract lifecycle.

## Contract versions
| Version | Change | Compatibility expectation |
|---|---|---|
| 1.0.0 | Initial mock household visit, referral and service aggregate event envelope | Baseline |
| 1.1.0 | Adds optional `clientCorrelationId` | Backward-compatible |
| 2.0.0 | Adds required `sourceSystem` and `stock_movement` event type | Breaking for older producers that omit `sourceSystem` |

## Implemented capabilities
- Versioned local contract registry and strict required/optional field validation.
- Payload version, event type and ISO date validation.
- Compatibility report identifying added optional fields, newly required fields and event-type changes.
- Idempotent event ingestion by contract version and event ID.
- Quarantine of invalid payloads with machine-readable validation errors.
- FastAPI endpoints for contract discovery, compatibility, validation, event ingestion and error inspection.

## Run
```bash
pip install -r requirements.txt
uvicorn project_17_echis_contracts.api:app --host 127.0.0.1 --port 8017
python -m pytest -q project_17_echis_contracts/tests
```

## Scope and limitations
These are portfolio-owned mock contracts. They are not official Ethiopian eCHIS schemas, MoH implementation guides, production API contracts or evidence of eCHIS integration. Version numbers and example event types are illustrative. The simulator does not implement OAuth, mutual TLS, signed messages, durable event storage, delivery acknowledgements, retry scheduling, dead-letter replay, schema registry governance, or live endpoint connectivity.

Idempotency is process-local and uses the pair of contract version and event ID. The error queue is in memory. No personal or patient data is needed; use only synthetic payloads.

Before real integration, obtain an authorized eCHIS contract and version policy, confirm field semantics with the system owner, add authentication and transport security, implement durable idempotent delivery and acknowledgement semantics, and run provider/consumer contract tests against an approved sandbox.

## Tests
Tests cover version-specific validation, optional and required field evolution, compatibility classification, invalid payload quarantine, idempotent event ingestion and strict API schemas.