# Project 21 — Public-Health Data Lakehouse & ETL Pipeline

**Status:** Implemented reference pipeline; CI passed in run [50048901593](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50048901593). **Data mode:** synthetic aggregate programme data only.

## Purpose

Project 21 implements a small, reproducible medallion-style pipeline using a strict dataset contract and three explicit layers:

1. **Raw:** canonical JSONL source-batch capture with SHA-256 content identity.
2. **Validated:** SQLite persistence and rejection handling using Project 38's existing `validate_row` and `run_etl` functions.
3. **Curated:** monthly, regional and indicator-level aggregates exported as JSON and CSV, with a machine-readable manifest.

Project 20 remains the downstream quality and lineage observability layer. Project 21 does not duplicate its scorecards or review workflow.

## Key engineering controls

- Versioned input contract (`public-health-indicator-observation`, version `1.0.0`) with explicit required fields and no undeclared properties.
- Batch IDs constrained to safe filename characters.
- Raw source batches stored separately from validated SQLite data and curated outputs.
- SHA-256 checksums for raw, validated and curated artifacts.
- Idempotent replay: same batch ID and same source content returns the existing manifest.
- Collision protection: same batch ID with changed content is rejected; existing raw content is never silently overwritten.
- Invalid rows are rejected by the existing Project 38 ETL validator and counted in the batch manifest.
- Field and transformation lineage is recorded from raw source through validated records to curated aggregates.
- Atomic file replacement for generated JSON/CSV artifacts.

## Run

From the repository root:

```bash
python -m project_21_lakehouse.benchmark
python -m pytest -q project_21_lakehouse/tests
```

The benchmark writes `project_21_lakehouse/output/lakehouse-manifest.json`.

## Layer layout

```text
lakehouse/
  raw/<batch-id>.jsonl
  validated/<batch-id>.sqlite
  curated/<batch-id>.json
  curated/<batch-id>.csv
  manifests/<batch-id>.json
```

The benchmark uses a temporary lakehouse root so repeated CI runs are reproducible and do not overwrite repository data.

## Relationship to adjacent projects

- **Project 38:** authoritative existing row-validation and SQLite ETL implementation reused by this project.
- **Project 20:** quality scorecards, rule-based anomalies and human review; can consume the Project 21 batch manifest and lineage declarations.
- **Project 23:** planned indicator and cohort analytics can build on the curated regional/monthly output.
- **Project 49:** existing programme performance scorecard remains a separate executive reporting layer.

## Limitations

- Local filesystem and SQLite reference implementation; this is not a distributed lakehouse, cloud data platform or production data warehouse.
- Raw files are append-once by application batch ID, but storage-level WORM/object-lock, encryption-at-rest policy and backup/DR are not configured.
- No distributed orchestration, scheduler, streaming ingestion, schema registry service, catalog service or concurrent writer coordination is implemented.
- Curated means are illustrative technical aggregates, not official programme indicator definitions or approved denominator logic.
- No live DHIS2, eCHIS, OpenHIM, cloud object store or production scheduler is connected.
- Synthetic aggregate data only; no patient-level records.
