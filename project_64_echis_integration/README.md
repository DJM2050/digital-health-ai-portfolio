# Project 64 — eCHIS Interoperability Adapter & Contract Test Lab

**Status: versioned synthetic event contract, validation API, idempotent replay/conflict handling and generic FHIR Parameters envelope implemented.** No official eCHIS schema is used.

## Implemented

- Strict portfolio-owned event envelope with contract version and allowed event types.
- ISO-8601 timestamp and required field checks.
- In-memory idempotent ingestion; exact replay is acknowledged and changed-payload key reuse conflicts.
- Generic FHIR Parameters envelope for carrying event metadata; not a profiled clinical resource mapping.
- FastAPI validation/ingest endpoints and tests.
- Explicit adapter to the existing Project 17 mock contract v2.0.0, with the Project 17 validator confirming compatibility when the required facility mapping is present.

## Run

```bash
python -m pytest -q project_64_echis_integration/tests
python -m project_64_echis_integration.benchmark
```

## Not implemented / release gates

No live eCHIS endpoint, MoH schema, official profile, OAuth/mTLS, durable event store, delivery acknowledgement protocol, retry scheduler, reconciliation with a national server or government sandbox testing. The contract is invented solely for this portfolio. Obtain the current authorized contract and sandbox access before mapping real workflows or data.

**Evidence boundary:** simulated contract engineering only; do not claim eCHIS deployment or approved national interoperability.
