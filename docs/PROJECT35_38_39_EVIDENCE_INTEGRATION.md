# Integrated Evidence Flow — Projects 35, 38 and 39

## Purpose

This integration consumes the actual machine-readable outputs from the Project 35 AI evaluation runner and Project 38 ETL quality report, then produces a Project 39 governance assessment. It demonstrates evidence lineage across AI evaluation, data engineering and release governance.

## Run locally

```bash
python -m app.evaluation.runner --output project35-evaluation-report.json
python -m project_38_public_health_analytics.run --output-dir project-38-public-health-analytics/output
python -m project_39_ai_governance.run \
  --project35-report project35-evaluation-report.json \
  --project38-quality project-38-public-health-analytics/output/data_quality_report.json \
  --accountable-owner synthetic-review-owner \
  --output project39-integrated-governance-report.json
```

## Conservative evidence handling

Project 35 contributes Recall@k and abstention accuracy. Project 38 currently contributes accepted/rejected row counts. It does **not** yet emit field-level completeness or record-level source lineage. The adapter does not mislabel row acceptance as completeness and does not invent lineage values. It marks those controls unavailable and assigns conservative zero values so the governance assessment returns a hold pending stronger evidence.

This is intentional: a governance pipeline should expose evidence gaps rather than convert missing evidence into a pass.

## Current boundary

All data is synthetic. This is not a clinical safety case, regulatory assessment, production data pipeline or authorization to deploy. Human approvals remain mandatory even when automated checks pass.
