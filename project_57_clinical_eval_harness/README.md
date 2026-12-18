# Project 57 — Clinical AI Evaluation & Regression Harness

**Status: DESIGN BASELINE ADDED — implementation and validation pending.** This project is now registered in the portfolio. The repository does not yet claim model training, production deployment, clinical validation, government integration or research publication for this project.

## Objective

A common evaluation contract for grounded LLM responses, ASR, TTS and terminology; safety, abstention, subgroup, regression and reviewer adjudication reporting.

## Proposed engineering stack

Python, pytest, Pydantic, JSONL, scikit-learn metrics, optional MLflow

## Implementation boundary

Build on Projects 26, 29, 35 and 44 rather than duplicating them. Initial fixtures remain synthetic and non-clinical; clinical metrics require expert-authored reference standards.

## Delivery increments

1. **Contract and governance:** define data schemas, provenance, consent/licensing, threat model, model/task boundaries and acceptance criteria.
2. **Baseline:** implement a deterministic, reproducible baseline using synthetic or explicitly licensed/consented material.
3. **Model or service experiment:** add the selected model/provider behind a replaceable adapter; record exact versions, hardware, configuration and artifacts.
4. **Evaluation:** execute frozen hold-out tests, regression and subgroup analysis; publish failures and limitations.
5. **Operationalization:** package, monitor, document rollback and complete security/privacy review before any deployment claim.

## Acceptance evidence

Versioned datasets; deterministic replay; task-specific metrics; false-safe/unsafe analysis; language slices; confidence intervals where sample sizes permit; release gate and report provenance.

## Dependencies and integration

- Portfolio foundations: Projects 19, 25, 26, 27, 28, 29, 35, 39, 41, 43 and 44 where relevant.
- Digital-health workflow and interoperability: Projects 36, 37, 42 and 51 where relevant.
- Shared cross-project evaluation and governance: Projects 13, 20, 30, 31, 33 and 57.

## Evidence wording

Do not call synthetic task accuracy clinical accuracy. Clinical validation requires approved protocols, qualified reviewers and representative data.

**Evidence class:** planned portfolio engineering work until implementation artifacts and tests are committed. All health-related examples must remain synthetic or appropriately licensed/consented. No diagnosis, triage, prescribing or autonomous care decisions are authorized by this demonstration.
