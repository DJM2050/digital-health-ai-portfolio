# Project 39 — AI Quality, Safety & Governance Control Plane

## Purpose

Translate AI governance principles into repeatable engineering controls and release evidence. This is a synthetic portfolio reference implementation, not a production governance platform.

## Implemented

- Configurable thresholds for retrieval Recall@k, source-ID citation precision, abstention accuracy, data completeness and lineage coverage.
- Release blockers for open critical/high incidents.
- Required model version, dataset version and accountable owner.
- Evidence adapter consuming Project 35 evaluation JSON and Project 38 ETL quality-count JSON.
- Conservative handling of missing Project 38 evidence: row acceptance is not mislabeled as field-level completeness; unavailable completeness and source-lineage controls are marked as zero and fail closed.
- Machine-readable JSON report with per-control status, source evidence references and explicit human approval requirements.
- Structured audit-event schema.
- Unit tests for threshold failures, incident blocking, missing ownership, evidence inconsistency and unavailable lineage.
- CI generation and artifact upload for the Project 35 evaluation report and integrated Project 39 governance report.

## Decision semantics

- `HOLD_FOR_HUMAN_REVIEW`: one or more configured controls failed or required evidence is unavailable.
- `ELIGIBLE_FOR_HUMAN_APPROVAL`: all automated checks passed; the report still does not authorize deployment.
- `automated_release_authorization` is always false.

## Role relevance

The project makes AI/ML governance, technical quality assurance, risk management, accountability and executive release oversight inspectable. It consolidates evidence from Project 35 AI evaluation and Project 38 data engineering, complementing Project 37 interoperability checks.

## Run

From the repository root:

```bash
python -m app.evaluation.runner --output project35-evaluation-report.json
python -m project_38_public_health_analytics.run --output-dir project-38-public-health-analytics/output
python -m project_39_ai_governance.run \
  --project35-report project35-evaluation-report.json \
  --project38-quality project-38-public-health-analytics/output/data_quality_report.json \
  --accountable-owner synthetic-review-owner \
  --output project39-integrated-governance-report.json
python -m pytest -q project_39_ai_governance/tests
```

## Evidence boundaries

All inputs are synthetic. Project 38 currently emits accepted/rejected row counts, not field-level completeness or record-level source lineage. The adapter intentionally treats those controls as unavailable rather than fabricating values. Project 35 citation precision measures source-ID overlap, not semantic entailment. The pipeline does not establish clinical validity, fairness, privacy compliance or regulatory conformity. It does not connect to production telemetry, clinical incident systems, model registries, identity providers or SIEM. Human clinical/programme, security/privacy and technical approvals remain mandatory.
