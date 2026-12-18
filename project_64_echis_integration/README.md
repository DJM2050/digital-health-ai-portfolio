# Project 64 — eCHIS Interoperability Adapter & Contract Test Lab

**Status: versioned synthetic event contract, validation API, durable SQLite idempotency, restart recovery and Project 17 mock-contract bridge implemented.** No official eCHIS schema is used.

## Implemented

- Strict portfolio-owned event envelope with contract version, allowed event types and a 1 MiB serialized event limit.
- Rejects non-JSON-serializable payloads and malformed event-type values before persistence.
- ISO-8601 timestamp and required field checks.
- SQLite event store with unique event/idempotency constraints, canonical payload digest, transactional insert and exact replay acknowledgement.
- Restart recovery and collision handling for changed payloads or event-ID reuse.
- Timezone-aware ISO-8601 validation; no timezone-naive timestamps accepted.
- Generic FHIR Parameters envelope for carrying event metadata; not a profiled clinical resource mapping.
- FastAPI validation/ingest endpoints and tests.
- Explicit adapter to the existing Project 17 mock contract v2.0.0, with the Project 17 validator confirming compatibility when the required facility mapping is present.

## Run

```bash
python -m pytest -q project_64_echis_integration/tests
python -m project_64_echis_integration.benchmark

# Optional durable database location; use synthetic fixtures only
export PROJECT64_EVENT_DATABASE=./project_64_echis_integration/output/events.sqlite3
```

## Not implemented / release gates

No live eCHIS endpoint, MoH schema, official profile, OAuth/mTLS, encryption-at-rest, delivery acknowledgement protocol, retry scheduler, reconciliation with a national server or government sandbox testing. SQLite durability is a local demonstration, not a distributed production database. The API defaults to an in-memory database to keep tests and local runs isolated; set `PROJECT64_EVENT_DATABASE` to an explicit filesystem path to retain synthetic events across restarts. Do not store patient or production health data in this reference service. The file contains raw synthetic payload JSON and is not approved for any patient information; production requires approved storage encryption, access controls, retention and backup controls. The contract is invented solely for this portfolio. Obtain the current authorized contract and sandbox access before mapping real workflows or data.

**Evidence boundary:** simulated contract engineering only; do not claim eCHIS deployment or approved national interoperability.
