# Project 54 — Ethiopian Multilingual TTS Adaptation Lab

**Status: DESIGN BASELINE ADDED — implementation and validation pending.** This project is now registered in the portfolio. The repository does not yet claim model training, production deployment, clinical validation, government integration or research publication for this project.

## Objective

Text/audio alignment, pronunciation lexicons, speaker consent, VITS/XTTS experiment boundary, synthesis quality, intelligibility and streaming-ready inference interface.

## Proposed engineering stack

Coqui TTS-compatible interfaces, VITS/XTTS research adapters, PyTorch, phonemizer where supported, soundfile

## Implementation boundary

No TTS model training or streaming optimization is claimed. Start with consented/licensed speech, verified text-audio alignment and a reproducible baseline; do not clone identifiable voices without explicit authorization.

## Delivery increments

1. **Contract and governance:** define data schemas, provenance, consent/licensing, threat model, model/task boundaries and acceptance criteria.
2. **Baseline:** implement a deterministic, reproducible baseline using synthetic or explicitly licensed/consented material.
3. **Model or service experiment:** add the selected model/provider behind a replaceable adapter; record exact versions, hardware, configuration and artifacts.
4. **Evaluation:** execute frozen hold-out tests, regression and subgroup analysis; publish failures and limitations.
5. **Operationalization:** package, monitor, document rollback and complete security/privacy review before any deployment claim.

## Acceptance evidence

Speaker consent and withdrawal; text normalization; held-out speakers; intelligibility and pronunciation review; latency/RTF; artifact and voice-safety checks.

## Dependencies and integration

- Portfolio foundations: Projects 19, 25, 26, 27, 28, 29, 35, 39, 41, 43 and 44 where relevant.
- Digital-health workflow and interoperability: Projects 36, 37, 42 and 51 where relevant.
- Shared cross-project evaluation and governance: Projects 13, 20, 30, 31, 33 and 57.

## Evidence wording

Claim fine-tuning only with training logs, consent evidence, held-out evaluation and listener review. Streaming optimization needs measured end-to-end latency.

**Evidence class:** planned portfolio engineering work until implementation artifacts and tests are committed. All health-related examples must remain synthetic or appropriately licensed/consented. No diagnosis, triage, prescribing or autonomous care decisions are authorized by this demonstration.
