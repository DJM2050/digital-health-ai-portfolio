# Project 56 — Health AI Multimodal Data Engineering Pipeline

**Status: permission-aware dataset manifest, duplicate detection and deterministic speaker-disjoint split tooling implemented.** Payloads are not bundled.

## Implemented

- Required provenance, source permission, modality, language and content digest checks.
- Duplicate record and duplicate-content detection.
- Speaker-grouped SHA-256 holdout split to reduce speaker leakage.
- Manifest digest and machine-readable report.
- Synthetic metadata benchmark and tests.

## Run

```bash
python -m pytest -q project_56_health_ml_data_pipeline/tests
python -m project_56_health_ml_data_pipeline.benchmark
```

## Not implemented / release gates

No patient dataset ingestion, actual audio processing, transcription, augmentation, de-identification certification or dataset publication. The current pipeline stores manifests and hashes, not text/audio content. Before using source data: confirm legal basis, consent/licence, purpose limitation, retention, access controls, withdrawal/deletion, PII screening, annotation provenance and train/evaluation separation. Speaker-disjoint splits require stable, privacy-reviewed speaker identifiers.

**Evidence boundary:** synthetic metadata fixtures are not an operational health dataset.
