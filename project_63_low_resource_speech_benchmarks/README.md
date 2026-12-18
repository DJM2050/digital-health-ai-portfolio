# Project 63 — Low-Resource Ethiopian Speech Benchmark & Research Toolkit

**Status: DESIGN BASELINE ADDED — implementation and validation pending.** This project is now registered in the portfolio. The repository does not yet claim model training, production deployment, clinical validation, government integration or research publication for this project.

## Objective

Open evaluation scripts and benchmark methodology for Amharic, Afaan Oromoo and Tigrinya speech tasks, with dialect, domain, noise and code-switch metadata.

## Proposed engineering stack

Python, jiwer, Hugging Face Datasets-compatible schema, audio manifests, reproducible CLI

## Implementation boundary

No representative benchmark corpus or published research contribution is claimed. Start with a public/consented dataset inventory and synthetic metadata fixtures; dataset publication requires licence and consent review.

## Delivery increments

1. **Contract and governance:** define data schemas, provenance, consent/licensing, threat model, model/task boundaries and acceptance criteria.
2. **Baseline:** implement a deterministic, reproducible baseline using synthetic or explicitly licensed/consented material.
3. **Model or service experiment:** add the selected model/provider behind a replaceable adapter; record exact versions, hardware, configuration and artifacts.
4. **Evaluation:** execute frozen hold-out tests, regression and subgroup analysis; publish failures and limitations.
5. **Operationalization:** package, monitor, document rollback and complete security/privacy review before any deployment claim.

## Acceptance evidence

Reproducible splits; benchmark card; WER/CER by language and slice; annotation protocol; inter-annotator agreement; licensing and privacy review; reproducible baseline.

## Dependencies and integration

- Portfolio foundations: Projects 19, 25, 26, 27, 28, 29, 35, 39, 41, 43 and 44 where relevant.
- Digital-health workflow and interoperability: Projects 36, 37, 42 and 51 where relevant.
- Shared cross-project evaluation and governance: Projects 13, 20, 30, 31, 33 and 57.

## Evidence wording

Claim open-source contribution/publication only after public release, attribution, reproducibility and accepted publication or documented community adoption.

**Evidence class:** planned portfolio engineering work until implementation artifacts and tests are committed. All health-related examples must remain synthetic or appropriately licensed/consented. No diagnosis, triage, prescribing or autonomous care decisions are authorized by this demonstration.
