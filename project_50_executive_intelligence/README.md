# Project 50 — Executive Digital Health Programme Intelligence

Project 50 consolidates existing portfolio evidence into one executive-facing management review pack. It integrates eight generated evidence inputs across AI evaluation, public-health data quality, forecast diagnostics, AI governance, operational ML, service operations, incident pipeline and programme scorecards.

## End-to-end workflow

1. Generate upstream evidence with the repository CI commands for Projects 35, 38, 39, 43, 46, 48 and 49.
2. Run `python -m project_50_executive_intelligence.run --root .`.
3. Review `output/executive-report.json` for machine-readable evidence, provenance, management attention and decision boundaries; open `output/index.html` for the local executive view.

CI executes this sequence and uploads both Project 50 outputs as a build artifact.

## Integration contract

The executive engine reads existing outputs from Project 35 retrieval evaluation; Project 38 data-quality and forecast-evaluation reports; Project 39 integrated AI governance; Project 43 operational ML evaluation; Project 46 operations control-plane evidence; Project 48 integrated incident pipeline; and Project 49 programme scorecard.

Every input appears in an evidence register with its source path and presence state. Missing inputs yield INCOMPLETE, not a pass. Invalid quality counts fail closed. Governance holds and human accountability are preserved.

## Demonstrated outcomes

- One reproducible executive pack spanning eight evidence domains.
- Source-path provenance for every input.
- Consolidated AI, data, model, incident and programme indicators.
- Management-attention list and missing-evidence handling.
- HTML evidence viewer with escaped untrusted strings.
- Automated tests for integration, fail-closed behavior, count validation and output escaping.

## Run locally

    python -m pytest -q project_50_executive_intelligence/tests
    python -m project_50_executive_intelligence.run --root .

## Limitations

This is a synthetic portfolio integration, not a live executive information system. All upstream evidence is synthetic or hand-authored. There are no live DHIS2/eCHIS feeds, production telemetry, patient records, official programme targets, donor submissions, clinical outcomes or production identity controls. Project 50 does not independently validate upstream metrics. It does not authorize model release, automated remediation, clinical use or funding allocation. Regional differences remain descriptive only.

This demonstrates integration architecture and evidence governance; it does not establish a deployed Last Mile Health, Ministry of Health or facility system.
