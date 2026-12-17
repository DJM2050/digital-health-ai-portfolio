# Project 19 — Health Terminology Mapping & Value-Set Service

**Status:** Implemented synthetic reference service; CI validation pending. **Data mode:** synthetic mappings only.

## Purpose
Demonstrate governed code mapping across health information systems. The service resolves exact source-system/code pairs, reports ambiguous display matches without selecting a candidate, and queues unmapped codes for accountable human review. It complements Projects 14–17: structural/profile and message-contract validation are not substitutes for semantic terminology alignment.

## Implemented capabilities
- Versioned local mapping register with source and target systems, codes, displays, provenance reference and approver metadata.
- Deterministic exact matching on source system plus source code.
- Normalized display fallback that returns an explicit ambiguous result when multiple candidates exist; no automatic selection is made.
- Unmapped and ambiguous items create a deduplicated review-queue entry.
- A reviewer can create an approved mapping from an open queue item; subsequent lookups resolve by exact code.
- Strict API request schemas and a reproducible synthetic benchmark covering exact, ambiguous and unmapped outcomes.

## Run
```bash
pip install -r requirements.txt
uvicorn project_19_terminology.api:app --host 127.0.0.1 --port 8019
python -m pytest -q project_19_terminology/tests
python -m project_19_terminology.benchmark
```

## API
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health/live` | Synthetic-only health status |
| GET | `/v1/mappings` | Active mapping snapshot and local version |
| POST | `/v1/resolve` | Exact, ambiguous or unmapped resolution |
| POST | `/v1/mappings` | Add a reviewed mapping |
| GET | `/v1/review-queue?status=open` | Inspect unresolved terminology items |
| POST | `/v1/review-queue/{queue_id}/map` | Resolve a queue item with reviewer and provenance |

## Governance and limitations
The seeded mappings are illustrative synthetic examples, not WHO, ICD, LOINC, SNOMED CT, national indicator, Ethiopian Ministry of Health or official eCHIS/DHIS2 terminology. The service does not redistribute licensed terminology, infer clinical equivalence, calculate value-set membership or connect to a terminology server. Human reviewer identity and approval are caller-supplied metadata, not identity-backed authorization. State and map versions are in memory and are not durable or centrally governed.

Before operational use, define terminology ownership, authoritative releases, license constraints, concept lifecycle and deprecation policy; implement durable versioned storage, authenticated reviewer roles, value-set expansion semantics, provenance retention and approved terminology-server integration. Ambiguous and unmapped concepts must be resolved by qualified terminology owners, not automatically guessed.

## Tests and evidence
Tests cover exact code resolution, ambiguous display matching, unmapped review queue creation and deduplication, human-reviewed mapping, duplicate prevention and strict API validation. The benchmark writes `output/terminology-report.json` and asserts all three resolution outcomes.