# Project 16 — DHIS2 Metadata & Aggregate Exchange Sandbox

**Status:** Implemented synthetic exchange reference service; repository CI passed (run 49815856288). **Data mode:** synthetic mock metadata and aggregate values only.

## Purpose
Demonstrate governed aggregate-data exchange patterns without connecting to a live DHIS2 instance. The project adds a versioned mock metadata catalog, dataset/org-unit/data-element validation, monthly period checks, duplicate-key detection, idempotent import, normalized export and source-to-aggregate reconciliation.

## Implemented capabilities
- Versioned mock metadata snapshot (`demo-2026.1`) with one synthetic monthly dataset, one synthetic organisation unit and three integer data elements.
- Strict validation of dataset, organisation unit, `YYYYMM` period, data-element membership, non-negative integer values and duplicate data-value keys.
- Idempotent imports based on canonical JSON SHA-256 digest.
- Rejected payload quarantine with validation paths/codes; rejected records cannot be exported.
- Normalized export of accepted payloads and reconciliation against expected aggregate values.
- FastAPI endpoints for metadata, validation, import, record lookup, export and reconciliation.

## Run
```bash
pip install -r requirements.txt
uvicorn project_16_dhis2_exchange.api:app --host 127.0.0.1 --port 8016
python -m pytest -q project_16_dhis2_exchange/tests
```

## API
- `GET /v1/metadata` — inspect the synthetic metadata snapshot.
- `POST /v1/validate` — validate an aggregate payload.
- `POST /v1/import` — validate and record an import.
- `GET /v1/import/{id}` — inspect the import outcome.
- `GET /v1/export/{id}` — export an accepted payload.
- `POST /v1/reconcile` — compare imported values with expected values.

## Scope and limitations
Identifiers and metadata are invented synthetic fixtures, not DHIS2 UIDs, national metadata or approved indicator definitions. The validator covers one simple monthly aggregate dataset and integer values; it does not implement the full DHIS2 metadata model, category combinations, option sets, organisation-unit hierarchy validation beyond a fixed catalog, analytics, dataValueSets API semantics, authentication, server-side import/export, conflict handling against a live server, or durable retry queues.

The import ledger is in memory and its idempotency is process-local. Export returns the stored synthetic payload; it does not transmit to DHIS2. The reconciliation endpoint compares values supplied in the request and does not infer missing values or change data. No MoH/EPHI/DHIS2 endpoint, credentials or patient-level data are used.

Before real integration, obtain the authorized DHIS2 metadata export and API contract, map local codes under accountable data governance, test against a controlled sandbox, implement authentication and durable retry/reconciliation, and validate indicator/period/organisation-unit semantics with programme owners.

## Tests
Tests cover metadata-backed validation, unknown metadata and periods, duplicate keys, idempotent import, rejected-export denial, reconciliation differences and strict API schemas.