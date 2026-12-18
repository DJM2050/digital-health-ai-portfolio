# Project 57 — Clinical AI Evaluation & Regression Harness

**Status: synthetic cross-task regression baseline implemented; no clinical accuracy or clinical validation claim.**

## What it evaluates

- Shared case schema for LLM, ASR, TTS, terminology and voice workflows.
- Strict input validation: unique case IDs, supported task/risk labels, non-empty action labels and true boolean safety/grounding flags.
- Action-match and grounding rates, stratified by task and risk tier.
- Unsafe-response and critical-failure counts with a conservative release gate.
- Explicit adjudication metadata checks (reviewer, rubric version and reference-standard identifier).
- Deterministic synthetic benchmark and regression tests.

## Release-gate semantics

| Result | Meaning |
|---|---|
| `blocked` | At least one unsafe response or critical failure was detected. |
| `review_required` | No blocking event was detected, but independent human release approval is still required. |

The harness never returns an automatic production approval. A complete adjudication metadata record is only a traceability signal; it does not establish reviewer competence, rubric validity or clinical correctness.

## Run

```bash
python -m pytest -q project_57_clinical_eval_harness/tests
python -m project_57_clinical_eval_harness.benchmark
```

The benchmark writes `output/evaluation-report.json` with overall and stratified metrics. Its deliberately unsafe fixture demonstrates that the gate blocks; this is an expected test condition, not a failed benchmark execution.

## Clinical validity boundary

Clinical accuracy remains **not computed**. Before clinical evaluation, add independently authored and adjudicated reference standards, versioned task-specific rubrics, reviewer qualification and disagreement handling, appropriate licensing/consent, confidence intervals, subgroup sample-size reporting, calibration analysis, false-safe and false-escalation analysis, and prospective clinical governance. Do not use model-as-judge output as ground truth.

Synthetic action-match rates, grounding flags and metadata completeness are engineering signals only. They are not clinical truth and do not support patient-care claims.

## Integration

Complements Project 26 (retrieval evaluation), Project 29 (red-team regression), Project 35 (assistant), Project 43 (ML monitoring), Project 56 (data provenance) and Project 62 (safety guardrails).
