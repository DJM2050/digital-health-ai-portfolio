# Project 49 — Programme Performance, Reporting Quality and Regional Variation Analytics

A reproducible analytics reference service built on Project 38's synthetic aggregate indicator contract. It produces an indicator scorecard, target attainment bands, descriptive trends, regional and facility summaries, reporting completeness/delay measures, and regional variation ranges.

## Run

```bash
uvicorn project_49_programme_performance.api:app --host 127.0.0.1 --port 8049
python -m pytest -q project_49_programme_performance/tests
python -m project_49_programme_performance.run
```

## Evidence

The CI generator uses 1,440 deterministic synthetic aggregate observations, three demonstration indicators, four fictional regions and 20 fictional facilities. Targets and values are illustrative. The API accepts only the declared aggregate observation schema and rejects additional fields.

## Limitations and responsible interpretation

This is not a validated programme monitoring system or donor reporting submission. It does not ingest official DHIS2 or eCHIS feeds, population denominators, geospatial/accessibility data, budgets, grants, intervention exposure or verified service outcomes. Regional variation is descriptive and cannot establish inequity, unmet need, programme effectiveness or causation. Demonstration targets are not official Ministry or donor targets. Do not use outputs to allocate funding, rank real facilities or make clinical decisions. Synthetic data only; no patient data.

## Vacancy relevance

Demonstrates data engineering, indicator analytics, reporting-quality controls, programme performance visualization inputs, regional stratification, API engineering, reproducible evidence and responsible interpretation. It does not claim experience operating a national programme monitoring system.
