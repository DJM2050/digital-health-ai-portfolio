# Project 39 — AI Quality, Safety & Governance Control Plane

A deterministic synthetic-data reference implementation for assessing AI-service release evidence across retrieval quality, citation precision, abstention behavior, data quality, lineage, incident severity, model/dataset versioning and accountable ownership.

## Run

From the repository root:

```bash
python -m project_39_ai_governance.run --output project39-governance-report.json
python -m pytest -q project_39_ai_governance/tests
```

For integrated Project 35 + Project 38 evidence, follow [the integration guide](../docs/PROJECT35_38_39_EVIDENCE_INTEGRATION.md).

## Controls

| Control area | Demonstration |
|---|---|
| Model quality | Recall@k and source-ID citation precision thresholds |
| Safety behavior | Abstention classification accuracy threshold |
| Data quality | Field-level completeness threshold |
| Data governance | Source-lineage coverage and dataset version |
| Incident management | Open critical/high incident release blockers |
| Accountability | Named accountable owner and model version |
| Auditability | Structured audit-event schema |

Thresholds are illustrative defaults in `Thresholds`; domain, clinical, programme, security and privacy owners must approve real thresholds and evidence definitions.

## Integration boundary

The evidence adapter consumes Project 35 evaluation output and Project 38 ETL quality counts. Project 38 does not yet emit field-level completeness or record-level lineage. Those missing controls are marked unavailable and fail closed; row acceptance is not treated as completeness. The pipeline is synthetic and does not connect to production systems.

## Safety and limitations

- Synthetic evidence only; no patient or operational data.
- Not a clinical validation framework, certification or regulatory assessment.
- A passing report is not authorization to deploy.
- Source-ID citation precision is not semantic citation entailment.
- Threshold checks do not assess clinical benefit, subgroup validity, calibration, privacy compliance or real-world performance.
- Audit events are structured records only; durable tamper-evident storage and identity integration are not implemented.
- Human review remains mandatory.
