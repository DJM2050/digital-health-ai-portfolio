# Project 60 — Amharic & Afaan Oromoo Health Terminology Normalization Workbench

**Status: DESIGN BASELINE ADDED — implementation and validation pending.** This project is now registered in the portfolio. The repository does not yet claim model training, production deployment, clinical validation, government integration or research publication for this project.

## Objective

Versioned local lexicons, orthographic variants, regional idioms, synonym candidates, ambiguity handling and human-reviewed mappings to approved terminology codes.

## Proposed engineering stack

Python, Unicode normalization, Pydantic, SQLite, optional FHIR CodeSystem/ConceptMap exports

## Implementation boundary

No clinically approved Ethiopian terminology corpus is included. Seed only synthetic examples; accept community/clinician contributions through a review and provenance workflow.

## Delivery increments

1. **Contract and governance:** define data schemas, provenance, consent/licensing, threat model, model/task boundaries and acceptance criteria.
2. **Baseline:** implement a deterministic, reproducible baseline using synthetic or explicitly licensed/consented material.
3. **Model or service experiment:** add the selected model/provider behind a replaceable adapter; record exact versions, hardware, configuration and artifacts.
4. **Evaluation:** execute frozen hold-out tests, regression and subgroup analysis; publish failures and limitations.
5. **Operationalization:** package, monitor, document rollback and complete security/privacy review before any deployment claim.

## Acceptance evidence

Unicode normalization tests; exact/fuzzy/ambiguous/unmapped outcomes; reviewer provenance; terminology versioning; regression corpus; no silent mapping of uncertain terms.

## Dependencies and integration

- Portfolio foundations: Projects 19, 25, 26, 27, 28, 29, 35, 39, 41, 43 and 44 where relevant.
- Digital-health workflow and interoperability: Projects 36, 37, 42 and 51 where relevant.
- Shared cross-project evaluation and governance: Projects 13, 20, 30, 31, 33 and 57.

## Evidence wording

Native-speaker contribution supports candidate review, not clinical terminology authority. Do not claim a validated national terminology set.

**Evidence class:** planned portfolio engineering work until implementation artifacts and tests are committed. All health-related examples must remain synthetic or appropriately licensed/consented. No diagnosis, triage, prescribing or autonomous care decisions are authorized by this demonstration.
