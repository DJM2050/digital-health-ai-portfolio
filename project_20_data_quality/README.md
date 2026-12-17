# Project 20 — Health Data Quality & Lineage Observatory

**Status:** Implemented synthetic reference service; repository CI validation pending. **Data mode:** synthetic aggregate programme data only.

## Purpose and boundary

Project 38 remains the system that validates rows, rejects invalid observations and persists accepted records. Project 20 consumes its ETL batch summary and source-row snapshot to provide a downstream observability layer. It does not reimplement ETL validation, change source records or silently repair data.

## Capabilities

- Versioned rule register with rule IDs, dimensions, severity, thresholds and accountable review owners.
- Batch scorecard for completeness, ETL acceptance/validity, uniqueness, reporting timeliness and lineage coverage.
- Field-level lineage declarations connecting Project 38 source fields to persisted target fields, with transformation/run metadata.
- Deterministic threshold-based findings for low acceptance, duplicate keys, delayed reporting, incomplete required fields, missing lineage and excessive rejected-row ratios.
- Finding lifecycle for human review, acceptance or false-positive disposition; no automated data mutation.
- Strict FastAPI schemas and reproducible JSON benchmark evidence.

## Run

From the repository root:

```bash
python -m project_20_data_quality.benchmark
python -m pytest -q project_20_data_quality/tests
uvicorn project_20_data_quality.api:app --host 127.0.0.1 --port 8020
```

The benchmark writes `project_20_data_quality/output/data-quality-lineage-report.json`.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health/live` | Synthetic-only status; explicitly reports no live DHIS2/eCHIS connection |
| GET | `/v1/rules` | Versioned quality rule register |
| POST | `/v1/assess` | Assess source rows, Project 38 ETL summary and lineage events |
| GET | `/v1/findings?status=open` | Inspect findings by review status |
| POST | `/v1/findings/{finding_id}/review` | Record a human review decision and note |

## Quality model

| Dimension | Evidence |
|---|---|
| Completeness | Per-required-field populated-row ratio |
| Validity | Accepted/input row ratio supplied by Project 38 ETL |
| Uniqueness | Duplicate-key count supplied by Project 38 ETL |
| Timeliness | Reporting-delay distribution; seven-day threshold is illustrative |
| Lineage | Coverage of required source fields by declared source-to-target events |

Thresholds are illustrative defaults, not Ethiopian Ministry of Health policy or approved programme data-quality standards. Rule ownership and thresholds require approval by the relevant data governance authority before operational use.

## Limitations

- Synthetic aggregate data only; no patient-level records and no live DHIS2, eCHIS, OpenHIM or national data platform connection.
- Lineage events are declared metadata, not independently captured runtime lineage.
- Findings, assessments and review decisions are held in memory; no durable database, identity provider, RBAC or immutable audit store is implemented.
- The observatory does not replace source-system validation, data stewardship, clinical/programme review or formal data-quality audits.
- No automatic correction, imputation, suppression or deletion of source data occurs.
