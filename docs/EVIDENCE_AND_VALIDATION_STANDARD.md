# Evidence, Testing and Validation Standard

## Purpose

A senior digital-health engineering portfolio must show that code has been specified, tested, secured, evaluated and documented—not merely that files exist. This standard defines the evidence required before a capability is described as implemented.

## 1. Evidence hierarchy
1. Source code is inspectable.
2. Automated tests reproducibly check behavior.
3. Integration tests validate system boundaries.
4. Evaluation reports measure quality against a defined dataset and method.
5. Operational evidence covers deployment, monitoring, backup, recovery and release controls.
6. Independent/domain review assesses workflow, safety and usability.
7. Production evidence identifies authorized environment, owner, version, date and operational outcomes.

A README claim without supporting evidence is insufficient.

## 2. Required test layers

| Layer | Minimum coverage |
|---|---|
| Unit | Business rules, validation, authorization, sync state transitions and mappings |
| API | Authentication, authorization, schemas, errors and rate limiting |
| Contract | FHIR profiles, DHIS2 API contract, simulated eCHIS contract and version compatibility |
| Integration | Database, outbox, API, adapter and model gateway |
| End-to-end | Synthetic field workflow from mobile capture to sync and supervisor review |
| Offline/resilience | Airplane mode, app restart, network loss, retry, duplicate submission, clock skew and conflict |
| Security | Secret/dependency scans, static analysis, RBAC negative tests, injection and abuse cases |
| AI evaluation | Retrieval relevance, groundedness, citation correctness, abstention, harmful output and subgroup performance |
| Performance | Reproducible p50/p95 latency, throughput, resource use and failure behavior |
| Accessibility/usability | Keyboard/screen-reader, language clarity, field usability and low-literacy design review |

## 3. AI/ML evaluation

For each model or retrieval system, document:
- Intended and prohibited use.
- Data source, licensing, synthetic/real status and rationale.
- Inclusion/exclusion criteria and data quality checks.
- Train/validation/test split and leakage controls.
- Baseline and comparison rationale.
- Task-appropriate metrics; do not rely on accuracy alone for imbalanced classification.
- Calibration, uncertainty and abstention where relevant.
- Subgroup analysis and fairness limitations.
- Error analysis and known failure modes.
- Model card, version, reproducibility and rollback plan.
- Human oversight and domain-expert review requirements.

A synthetic predictive model demonstrates data-science technique, not clinical efficacy. Do not describe portfolio models as clinically validated.

## 4. RAG evaluation

Measure and publish:
- Retrieval Recall@k and Precision@k against a labeled query set.
- MRR or nDCG where ranking quality is relevant.
- Citation precision and coverage.
- Groundedness / answer support rate.
- Correct abstention and false-abstention rates.
- Out-of-scope and prompt-injection behavior.
- Performance across supported languages with expert-reviewed translations.
- Regression results across prompt, model, embedding and corpus versions.

Project 35 currently uses local lexical retrieval. Qdrant is provisioned but not wired into the query path. Do not report vector-search or LLM metrics until those components are implemented and measured.

## 5. Interoperability evidence

For every adapter, maintain:
- System/version scope and authorized sandbox.
- Data-flow diagram and data controller/processor roles.
- FHIR profiles, resource versions and terminology bindings.
- HL7 v2 message types and segment mapping where applicable.
- DHIS2 metadata, indicator and organization-unit mapping.
- Error, retry, reconciliation and idempotency behavior.
- Contract tests and synthetic sample payloads.
- Audit and data-retention policy.

An adapter stub is a boundary design, not an integration. A local mock test is not proof of a national production connection.

## 6. Security and privacy evidence
- Threat model with assets, trust boundaries, threats and mitigations.
- Privacy impact assessment appropriate to intended data.
- Data inventory, purpose, minimization, retention and deletion policy.
- Authentication and authorization matrix.
- Encryption and key-management design.
- Secrets management; no credentials in source control.
- Dependency/container vulnerability scans.
- Audit-event design and sensitive-data redaction.
- Incident response and vulnerability disclosure process.
- Backup and recovery evidence.

## 7. Clinical safety boundary

This portfolio is not a clinical product. It must not diagnose, triage, prescribe, recommend treatment or autonomously determine patient care. Any future CDS capability would require approved clinical protocols, qualified clinical governance, hazard analysis, usability/human-factors review, privacy/security approval, regulatory assessment where applicable and validation in an authorized context before operational use.

## 8. Release evidence pack

Each release should include version/change summary, linked requirements and user stories, architecture decisions, automated test summary, security scan, AI evaluation where applicable, interoperability contract results, UAT sign-off template, open defects, deployment/rollback runbook, monitoring ownership and release approval.

## 9. CI interpretation

A passing GitHub Actions run means only that the configured workflow completed successfully for the referenced commit. It does not prove code coverage, clinical validity, security assurance, interoperability conformance, production deployment or field usability unless those checks are explicitly included and their results published.
