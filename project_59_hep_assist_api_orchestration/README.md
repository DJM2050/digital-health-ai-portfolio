# Project 59 — HEP Assist-Style API & Application Orchestration Reference

**Status: runnable FastAPI orchestration reference with demo bearer-token roles, source gates, retrieved-document injection checks, citation validation, SQLite audit and bounded request idempotency implemented.** Synthetic references only; not a Last Mile Health product.

## Implemented

- Strict request schema and English/Amharic/Afaan Oromoo/Tigrinya language allowlist.
- Demo bearer-token authorization with `frontline_worker`, `supervisor` and `platform_admin` roles; audit endpoint restricted to `platform_admin` and `auditor`.
- Fail-closed readiness when no token configuration is present.
- Clinical-decision prompt escalation before model invocation.
- Default retrieval reuses Project 44's explicit-language offline content pack for English, Amharic and Afaan Oromoo; it does not duplicate that corpus.
- Default response is extractive and returns retrieved text verbatim. No LLM or external endpoint is required for the default end-to-end path.
- Optional OpenAI-compatible model endpoint via Project 58's provider adapter (`HEP_ASSIST_MODEL_BASE_URL`, `HEP_ASSIST_MODEL_NAME`, optional `HEP_ASSIST_MODEL_API_KEY`); HTTPS required except localhost. The API labels model-assisted results as unvalidated and does not claim the endpoint is connected until an inference request is made.
- Retrieval-first execution; abstains if documents are absent or do not contain both source IDs and text.
- Project 62 retrieved-evidence inspection; documents containing detected instruction-injection phrases are not passed to the model.
- Response citation validation against retrieved source IDs; unsafe/uncited response text is not returned.
- SQLite metadata-only audit with hashed request IDs; raw prompts, generated text, source content and credentials are not persisted.
- Request-ID replay and changed-question/language conflict detection; bounded in-process idempotency cache.
- Response security/cache headers and correlation ID.
- FastAPI integration tests, synthetic benchmark and report.

## Run

From repository root:

```bash
export HEP_ASSIST_TOKENS='{"demo-worker-token":"frontline_worker","demo-supervisor-token":"supervisor","demo-admin-token":"platform_admin","demo-auditor-token":"auditor"}'
export HEP_ASSIST_AUDIT_DATABASE_PATH=./project59-audit.sqlite3
python -m pytest -q project_59_hep_assist_api_orchestration/tests
python -m project_59_hep_assist_api_orchestration.benchmark
uvicorn project_59_hep_assist_api_orchestration.api:app --host 127.0.0.1 --port 8059
```

Example non-clinical request:

```bash
curl -X POST http://127.0.0.1:8059/v1/assist \
  -H "Authorization: Bearer $demo-worker-token" \
  -H "Content-Type: application/json" \
  -d '{"request_id":"demo-request-001","question":"summarize public guidance","language":"en"}'
```

For the demo, tokens are supplied as JSON in `HEP_ASSIST_TOKENS`; use a real secret manager in an authorized environment. The default path uses Project 44's local, synthetic content and returns extractive answers; it never connects externally. An optional local vLLM/TGI-compatible endpoint can be configured with the variables above. Tigrinya is accepted by the API contract but currently abstains because Project 44's approved-language fixture pack only contains English, Amharic and Afaan Oromoo.

## Not implemented / release gates

No OIDC/OAuth2/JWT verification, token expiry/refresh/rotation/revocation, identity federation, rate limiting, request budgets, durable distributed idempotency, TLS termination, WAF, production model serving, mobile/web client or LMH integration. The local static bearer map is a demo access-control boundary only. SQLite audit must be backed up, access-controlled and externally protected before an operational claim. The cache is process-local and does not coordinate multiple replicas.

This is not a Last Mile Health system and does not provide clinical decision support. Real use requires approved use cases and source collections, official API contracts, institutional identity integration, security/privacy review, accountable clinical governance, independent evaluation and stakeholder authorization.
