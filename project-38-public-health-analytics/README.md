# Project 38 — Synthetic Public-Health Data Engineering & Analytics Lab

**Status:** Initial runnable reference implementation. Synthetic aggregate programme data only.  
**Purpose:** Demonstrate a reproducible public-health data workflow from synthetic data generation through quality validation, SQL persistence, time-aware forecasting baselines and subgroup error analysis.

## What it demonstrates

- Deterministic synthetic monthly programme-indicator data across four regions and twenty fictional facilities.
- Python ETL with schema checks, range validation, duplicate detection and rejected-row reporting.
- SQLite persistence with explicit primary keys and typed columns.
- Regional/monthly aggregation by indicator.
- Time-aware evaluation: the final six months are held out; earlier months are used for the moving-average baseline.
- Forecast error metrics (MAE, RMSE and WAPE) and region/indicator-level results.
- Reproducible JSON outputs and a data-quality summary.

## Run from the repository root

```bash
python -m project_38_public_health_analytics.run --output-dir project-38-public-health-analytics/output
python -m pytest project-38-public-health-analytics/tests -q
```

Outputs:
- `synthetic_indicators.csv`
- `analytics.sqlite`
- `data_quality_report.json`
- `forecast_evaluation.json`

The output directory is ignored by Git.

## Data model

One row represents an aggregate indicator observation for a fictional facility and month. It is not a patient-level record and contains no names, identifiers, addresses, clinical notes or real facility codes.

Indicators are illustrative programme measures:
- ANC4 coverage (%)
- Penta3 coverage (%)
- Institutional delivery coverage (%)

All values and facility/region names are synthetic. The data generator uses a fixed seed and deterministic construction so results can be reproduced.

## Evaluation method

For each region and indicator:
1. Aggregate facility observations to a monthly regional mean.
2. Train on the earlier monthly observations.
3. Hold out the final six months.
4. Predict each held-out month using the mean of the preceding three observed months.
5. Report MAE, RMSE and WAPE.

This is a transparent baseline, not a validated forecasting model. It does not estimate individual risk, diagnose, recommend treatment or support patient-level clinical decisions. It should be compared with stronger baselines and domain-reviewed assumptions before any programme use.

## Quality controls

The pipeline checks required fields, ISO month format, numeric ranges, completeness and reporting-delay bounds, and duplicate facility/month/indicator keys. Invalid rows are rejected and counted; they are not silently coerced into valid records.

## Limitations and next steps

- No real DHIS2/eCHIS connection or official indicator metadata.
- No real health facility, patient or service-delivery data.
- No causal inference, clinical prediction or intervention recommendation.
- No uncertainty intervals, formal seasonal model comparison or external validation.
- SQLite is used for a portable demonstration, not as a production data platform.
- Dashboard is not yet included; the exported aggregates can be consumed by Power BI or another BI tool after metric definitions and governance review.

A production-grade extension would add an approved indicator dictionary, versioned ETL contracts, lineage, scheduled orchestration, role-based access, privacy review, model comparison, uncertainty estimation, monitoring and an independently reviewed Power BI dashboard.
