# Project 64 — eCHIS Interoperability Adapter & Contract Test Lab

**Status: DESIGN BASELINE ADDED — implementation and validation pending.** This project is now registered in the portfolio. The repository does not yet claim model training, production deployment, clinical validation, government integration or research publication for this project.

## Objective

Versioned adapter boundary, payload mapping, validation, authentication placeholders, retry/idempotency and reconciliation for frontline digital-health workflows.

## Proposed engineering stack

FastAPI, Pydantic, FHIR R4 structures, DHIS2/eCHIS contract adapters, pytest

## Implementation boundary

Simulated contract only. Reuse Projects 17, 18 and 37; no live eCHIS endpoint, national API specification or government sandbox is assumed.

## Delivery increments

1. **Contract and governance:** define data schemas, provenance, consent/licensing, threat model, model/task boundaries and acceptance criteria.
2. **Baseline:** implement a deterministic, reproducible baseline using synthetic or explicitly licensed/consented material.
3. **Model or service experiment:** add the selected model/provider behind a replaceable adapter; record exact versions, hardware, configuration and artifacts.
4. **Evaluation:** execute frozen hold-out tests, regression and subgroup analysis; publish failures and limitations.
5. **Operationalization:** package, monitor, document rollback and complete security/privacy review before any deployment claim.

## Acceptance evidence

Versioned schemas; positive/negative fixtures; mapping register; identity and consent boundary; idempotent replay; error quarantine; authorized sandbox evidence.

## Dependencies and integration

- Portfolio foundations: Projects 19, 25, 26, 27, 28, 29, 35, 39, 41, 43 and 44 where relevant.
- Digital-health workflow and interoperability: Projects 36, 37, 42 and 51 where relevant.
- Shared cross-project evaluation and governance: Projects 13, 20, 30, 31, 33 and 57.

## Evidence wording

Use “eCHIS-compatible prototype” until official specifications, access, security review and government acceptance are evidenced.

**Evidence class:** planned portfolio engineering work until implementation artifacts and tests are committed. All health-related examples must remain synthetic or appropriately licensed/consented. No diagnosis, triage, prescribing or autonomous care decisions are authorized by this demonstration.
