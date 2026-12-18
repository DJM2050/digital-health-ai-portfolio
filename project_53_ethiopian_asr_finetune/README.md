# Project 53 — Ethiopian Low-Resource ASR Adaptation Lab

**Status: DESIGN BASELINE ADDED — implementation and validation pending.** This project is now registered in the portfolio. The repository does not yet claim model training, production deployment, clinical validation, government integration or research publication for this project.

## Objective

Audio dataset governance, speech preprocessing, language/dialect metadata, Whisper/SeamlessM4T/MMS adapter experiments, code-switch-aware transcription and WER/CER evaluation.

## Proposed engineering stack

Hugging Face Transformers, Whisper-family adapters, torchaudio, soundfile, jiwer, DVC (optional)

## Implementation boundary

No Amharic, Afaan Oromoo or Tigrinya ASR fine-tuning is claimed. Begin with licensed/public or consented recordings and a documented benchmark protocol; language coverage is determined by available reviewed data.

## Delivery increments

1. **Contract and governance:** define data schemas, provenance, consent/licensing, threat model, model/task boundaries and acceptance criteria.
2. **Baseline:** implement a deterministic, reproducible baseline using synthetic or explicitly licensed/consented material.
3. **Model or service experiment:** add the selected model/provider behind a replaceable adapter; record exact versions, hardware, configuration and artifacts.
4. **Evaluation:** execute frozen hold-out tests, regression and subgroup analysis; publish failures and limitations.
5. **Operationalization:** package, monitor, document rollback and complete security/privacy review before any deployment claim.

## Acceptance evidence

Consent/licence register; speaker-disjoint splits; sampling/normalization audit; WER/CER by language, dialect and condition; code-switch slices; human adjudication; model card.

## Dependencies and integration

- Portfolio foundations: Projects 19, 25, 26, 27, 28, 29, 35, 39, 41, 43 and 44 where relevant.
- Digital-health workflow and interoperability: Projects 36, 37, 42 and 51 where relevant.
- Shared cross-project evaluation and governance: Projects 13, 20, 30, 31, 33 and 57.

## Evidence wording

Report fine-tuning only after training and held-out evaluation. Native-speaker review is not equivalent to a representative speech corpus or independent linguistic certification.

**Evidence class:** planned portfolio engineering work until implementation artifacts and tests are committed. All health-related examples must remain synthetic or appropriately licensed/consented. No diagnosis, triage, prescribing or autonomous care decisions are authorized by this demonstration.
