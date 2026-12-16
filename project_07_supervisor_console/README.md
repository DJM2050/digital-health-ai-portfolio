# Project 07 — Supervisor Field Operations Console

**Status:** Implemented synthetic reference service; repository CI passed, including aggregation, filters, overdue logic, API ingestion, schema rejection and evidence generation. [CI run 49795503513](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/49795503513). **Data mode:** synthetic only.

## Purpose
A supervisor-facing operational console consolidating normalized field-work snapshots into team workload, overdue tasks, referral follow-up, device synchronization and operational exceptions. This is not clinical decision support.

## Capabilities
- Workload by assigned field worker, including total, open and overdue tasks.
- Overdue task and referral queues with explicit due timestamps and terminal-state rules.
- Device synchronization state and pending-item counts as supplied by the snapshot.
- Open exception queue and high/critical exception count.
- Region and facility filters, strict snapshot validation and timezone-aware timestamps.
- FastAPI ingestion/query endpoints and deterministic JSON report generation.

## Integration contract
The service consumes a normalized snapshot with tasks, referrals, devices and exceptions.
- Project 02: task identity, facility, assignee, status and timestamps map to the workflow concept. No Project 02 database connection is implemented.
- Project 06: referral identity, source/destination facilities, status and due timestamp map to referral coordination. No Project 06 database connection is implemented.
- Projects 36/42: device sync state and pending-item counts are supplied metadata. No Android device or sync API is contacted.
- Projects 40/49/50: output can be adapted into dashboard/programme intelligence inputs later; no direct integration is claimed.

## Run locally
Requires Python 3.11 and repository dependencies.
```bash
pip install -r requirements.txt
python -m project_07_supervisor_console.run
uvicorn project_07_supervisor_console.api:app --host 127.0.0.1 --port 8007
```
Submit the fixture:
```bash
curl -X POST http://127.0.0.1:8007/v1/snapshots -H "Content-Type: application/json" --data-binary @project_07_supervisor_console/fixtures/synthetic_snapshot.json
curl "http://127.0.0.1:8007/v1/console?as_of=2026-12-16T12:00:00Z"
```
OpenAPI documentation is served at /docs.

## Tests
```bash
python -m pytest -q project_07_supervisor_console/tests
```
Tests cover aggregation, overdue logic, filters, terminal-state handling, invalid states, timezone validation, API ingestion and fail-closed schema behavior.

## Security, privacy and clinical boundaries
Synthetic data only. No authentication, authorization, tenant isolation, encryption, persistent snapshot store, audit log, rate limiting or production observability. The API retains the latest snapshot in process memory. Do not expose it to a network or submit real health data.

Overdue is a timestamp-based operational rule, not clinical urgency. Sync status is reported metadata, not a live connectivity test. Exception severity is supplied by the source and is not independently assessed. Do not use this console to rank staff, allocate clinical resources or make patient-care decisions. Real deployment requires identity-backed access, privacy/threat assessment, source-system adapters, domain-approved definitions, field usability testing and operational assurance.

## Vacancy relevance
Demonstrates supervisor workflow design, operational reporting, API engineering, integration contract design, low-connectivity status visibility, data validation and governance boundaries. It does not claim live deployment or an official HEW supervisor workflow.
