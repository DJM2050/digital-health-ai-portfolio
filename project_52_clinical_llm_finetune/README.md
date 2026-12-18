# Project 52 — Clinical LLM Adaptation & Preference-Evaluation Lab

**Status: DESIGN BASELINE ADDED — implementation and validation pending.** This project is now registered in the portfolio. The repository does not yet claim model training, production deployment, clinical validation, government integration or research publication for this project.

## Objective

Open-weight model selection, reproducible LoRA/QLoRA experiments, optional DPO research track, prompt/data governance, terminology-aware task evaluation and clinician-feedback workflow.

## Proposed engineering stack

Transformers, PEFT, TRL, bitsandbytes, PyTorch, MLflow (optional), JSONL/Parquet

## Implementation boundary

No model has been fine-tuned in this project yet. Start with a reproducible model-card and baseline harness; use synthetic/de-identified, licensed data only. DPO/RLHF is a later gated experiment and must not optimize unsafe clinical compliance.

## Delivery increments

1. **Contract and governance:** define data schemas, provenance, consent/licensing, threat model, model/task boundaries and acceptance criteria.
2. **Baseline:** implement a deterministic, reproducible baseline using synthetic or explicitly licensed/consented material.
3. **Model or service experiment:** add the selected model/provider behind a replaceable adapter; record exact versions, hardware, configuration and artifacts.
4. **Evaluation:** execute frozen hold-out tests, regression and subgroup analysis; publish failures and limitations.
5. **Operationalization:** package, monitor, document rollback and complete security/privacy review before any deployment claim.

## Acceptance evidence

Model/adapter provenance; frozen train/validation/test split; leakage checks; baseline vs adapted comparison; resource/VRAM log; model card; rollback; clinician review protocol.

## Dependencies and integration

- Portfolio foundations: Projects 19, 25, 26, 27, 28, 29, 35, 39, 41, 43 and 44 where relevant.
- Digital-health workflow and interoperability: Projects 36, 37, 42 and 51 where relevant.
- Shared cross-project evaluation and governance: Projects 13, 20, 30, 31, 33 and 57.

## Evidence wording

Fine-tuned a named model only after an actual run, with base revision, dataset provenance, hyperparameters, measured evaluation and independent review. Never imply clinical reasoning or safe diagnosis from benchmark scores.

**Evidence class:** planned portfolio engineering work until implementation artifacts and tests are committed. All health-related examples must remain synthetic or appropriately licensed/consented. No diagnosis, triage, prescribing or autonomous care decisions are authorized by this demonstration.
