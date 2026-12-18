# Project 59 — HEP Assist-Style API & Application Orchestration Reference

**Status: runnable FastAPI orchestration reference with injectable retrieval/model adapters, source gates, safety checks and request idempotency implemented.** Synthetic references only.

## Implemented

- Strict request schema and language allowlist.
- Clinical-decision prompt escalation before model execution.
- Retrieval-first execution; abstains when no source IDs are returned.
- Response citation validation against retrieved source IDs.
- Metadata-only in-memory audit entries; raw prompts are not stored.
- Request-ID replay handling and changed-payload conflict detection.
- TestClient integration tests.

## Run

```bash
python -m pytest -q project_59_hep_assist_api_orchestration/tests
python -m project_59_hep_assist_api_orchestration.benchmark
uvicorn project_59_hep_assist_api_orchestration.api:app --host 127.0.0.1 --port 8059
```

## Not implemented / release gates

No LMH/HEP Assist connection, production identity provider, RBAC, durable audit store, distributed idempotency, encrypted transport configuration, rate limits, bounded retries, model serving or mobile/web client integration. Default providers do not connect to external services. This is not a Last Mile Health product and does not provide clinical decision support.

**Production gate:** approved use case, official API contracts, identity and role model, security/privacy review, durable storage, independent clinical evaluation and stakeholder authorization.
