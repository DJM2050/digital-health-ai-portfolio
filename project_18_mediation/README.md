# Project 18 — OpenHIM-Style Mediation & Routing Lab

**Status:** Implemented synthetic reference service; CI validation pending. **Data mode:** synthetic only.

## Purpose
Demonstrate a mediation layer between upstream health-system producers and downstream adapters. The project extends Projects 14–17 by providing route selection, adapter isolation, correlation propagation, idempotent dispatch, bounded retry and dead-letter inspection without claiming a live OpenHIM, eCHIS or DHIS2 integration.

## Implemented capabilities
- Explicit route registry binds allowed message types to a named adapter and bounded attempt policy.
- Adapter interface receives a normalized envelope with message ID, message type, source system, correlation ID and payload.
- Correlation IDs propagate through the adapter boundary for cross-service tracing.
- Idempotency keys prevent duplicate delivery; reuse with different content is rejected.
- Transient adapter failures are recorded with attempt history and can be retried within the configured attempt limit.
- Exhausted messages enter a dead-letter queue with route, correlation and failure context.
- Routes can be paused/resumed; inactive or disallowed routes fail closed.
- Strict FastAPI request models reject undeclared fields.

## Run
```bash
pip install -r requirements.txt
uvicorn project_18_mediation.api:app --host 127.0.0.1 --port 8018
python -m pytest -q project_18_mediation/tests
python -m project_18_mediation.benchmark
```

## API
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health/live` | Synthetic-only health status |
| POST | `/v1/routes` | Register route to an existing adapter |
| GET | `/v1/routes` | List route configuration |
| PATCH | `/v1/routes/{route_id}` | Activate/deactivate a route |
| POST | `/v1/messages` | Dispatch an envelope |
| GET | `/v1/messages/{message_id}` | Inspect message and attempt history |
| POST | `/v1/messages/{message_id}/retry` | Retry an eligible failed message |
| GET | `/v1/dead-letters` | Inspect exhausted messages |

The default API instance includes a synthetic echo adapter to make the route lifecycle runnable without credentials or external services.

## Security, reliability and integration boundaries
This is an in-memory reference lab. It does not implement durable queues, distributed locking, a scheduled retry worker, exponential backoff, circuit breakers, OAuth2, mutual TLS, message signatures, payload encryption, adapter credential vaulting, production authorization, rate limiting or operational alerting. The API currently exposes the built-in synthetic adapter only; external adapter registration is an in-process extension seam, not a public remote-adapter management endpoint. An in-memory idempotency registry is not sufficient for at-least-once delivery guarantees across restarts or replicas.

Before operational use, add durable transactional outbox/inbox storage, authenticated service identities, TLS/mTLS, signed message envelopes, secret management, backoff/jitter, poison-message controls, queue monitoring, audit retention and authorized provider/consumer contract tests. Integrate only against approved eCHIS/DHIS2/FHIR endpoints and their authoritative contracts.

## Tests and evidence
Tests cover correlation propagation, successful adapter delivery, idempotent dispatch, conflicting idempotency keys, retry recovery, dead-letter handling, route activation, message-type restrictions and strict API schemas. The benchmark creates `output/mediation-report.json` using synthetic adapter outcomes. CI success validates code paths and fixtures, not external interoperability or production resilience.