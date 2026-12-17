# Project 25 — Governed AI Model Gateway for Health Knowledge

**Status:** Implemented reference policy gateway; local deterministic stub only.

Provides task allowlisting, actor-role gate, bearer credential check, bounded prompt size, clinical-advice request blocking, per-actor in-memory sliding-window rate limit, policy version and SHA-256 prompt fingerprint logging without storing raw prompts. API: GET /health/live and POST /v1/generate. Run tests and `python -m project_25_governed_model_gateway.benchmark`.

No external provider SDK, inference, model hosting, secret vault, durable audit, distributed rate limiting, OIDC, tenant isolation, prompt-injection proofing or clinical validation is included. The response explicitly identifies that no inference occurred. Replace the stub only after security, privacy, data-residency, procurement and model-risk approvals.
