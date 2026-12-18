# Project 57 — Clinical AI Evaluation & Regression Harness

**Status: cross-task action, grounding and unsafe-output evaluation baseline implemented; no clinical accuracy benchmark claimed.**

## Implemented

- Shared case schema for LLM, ASR, TTS, terminology and voice tasks.
- Action-match rate, grounded-case rate and unsafe-response count.
- Release gate blocks when an unsafe case is present.
- Explicit refusal to calculate clinical accuracy without an adjudicated reference standard.
- Synthetic benchmark and unit tests.

## Run

```bash
python -m pytest -q project_57_clinical_eval_harness/tests
python -m project_57_clinical_eval_harness.benchmark
```

## Not implemented / release gates

No clinician-authored reference standard, calibrated confidence, statistical subgroup uncertainty, clinical metric suite, model-as-judge validation or continuous model registry integration. Extend using independently reviewed, appropriately licensed evaluation sets; separate verifiable and open-ended tasks; retain disagreement and provenance; measure false-safe and false-escalation behavior; and gate release by risk tier. Synthetic labels and action-match rates are not clinical truth.

**Integration:** complements Projects 26 (retrieval), 29 (red-team), 35 (assistant), 43 (operational ML) and 62 (safety).
