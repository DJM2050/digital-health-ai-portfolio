# Project 59 — HEP Assist-Style API & Application Orchestration Reference

**Status: DESIGN BASELINE ADDED — implementation and validation pending.** This project is now registered in the portfolio. The repository does not yet claim model training, production deployment, clinical validation, government integration or research publication for this project.

## Objective

API scaffolding and orchestration boundary connecting identity, workflow context, retrieval/model services, safety policy, audit metadata and mobile/web clients.

## Proposed engineering stack

FastAPI, Pydantic, OpenAPI, OAuth2/OIDC adapter boundary, async HTTP, contract tests

## Implementation boundary

Reference architecture only; not a Last Mile Health product or integration. Reuse Projects 35, 41, 42 and 51; keep CDS endpoints disabled unless clinically approved.

## Delivery increments

1. **Contract and governance:** define data schemas, provenance, consent/licensing, threat model, model/task boundaries and acceptance criteria.
2. **Baseline:** implement a deterministic, reproducible baseline using synthetic or explicitly licensed/consented material.
3. **Model or service experiment:** add the selected model/provider behind a replaceable adapter; record exact versions, hardware, configuration and artifacts.
4. **Evaluation:** execute frozen hold-out tests, regression and subgroup analysis; publish failures and limitations.
5. **Operationalization:** package, monitor, document rollback and complete security/privacy review before any deployment claim.

## Acceptance evidence

OpenAPI contract; RBAC and negative tests; timeout/retry budgets; correlation IDs; payload minimization; idempotency; client contract tests; safe abstention.

## Dependencies and integration

- Portfolio foundations: Projects 19, 25, 26, 27, 28, 29, 35, 39, 41, 43 and 44 where relevant.
- Digital-health workflow and interoperability: Projects 36, 37, 42 and 51 where relevant.
- Shared cross-project evaluation and governance: Projects 13, 20, 30, 31, 33 and 57.

## Evidence wording

Use “HEP Assist-style reference integration” rather than claiming HEP Assist development or LMH system access.

**Evidence class:** planned portfolio engineering work until implementation artifacts and tests are committed. All health-related examples must remain synthetic or appropriately licensed/consented. No diagnosis, triage, prescribing or autonomous care decisions are authorized by this demonstration.
