# Digital Health Portfolio — Prioritized Implementation Roadmap

## Strategic rule

Do not add projects to inflate the count. Build a small number of integrated demonstrations that close the largest vacancy-evidence gaps and reuse the existing 34-project AI/ML portfolio.

## Workstream 0 — Portfolio architecture and traceability
**Status:** Documentation baseline created in this branch.

Deliverables: role-specific landing page, requirement matrix, integrated architecture, existing project crosswalk, professional experience register, validation standard and prioritized roadmap.

Acceptance:
- Every material vacancy requirement has an evidence status.
- Professional claims are separate from synthetic demos.
- Existing AI/ML projects are linked, not duplicated.
- Known gaps are explicit.

## Workstream 1 — Strengthen Project 35 as the digital-health AI service
**Priority:** High.

1. Add formal domain models and API schemas for synthetic public-health knowledge/workflow context.
2. **Implemented:** optional Qdrant sparse-vector retrieval is wired into the assistant query flow, with deterministic feature hashing, lazy indexing, explicit local lexical fallback and bounded retry after degraded connections. This is not a learned embedding model.
3. Add an approved-model interface with deterministic mock mode for CI.
4. **Implemented initial baseline:** frozen 10-case synthetic evaluation set, Recall@k, Precision@k, MRR, hit-rate@k, source-ID citation precision, category-level retrieval/abstention metrics and abstention metrics; narrow deterministic abstention gate for explicit prescribing/dosage and patient-record exfiltration requests. A paired Qdrant-versus-lexical comparison command now runs against identical cases, with a dedicated live-Qdrant CI job and comparison artifact. See `docs/PROJECT35_AI_EVALUATION.md`. Expand with independent review, held-out cases, multilingual evaluation and semantic citation checks.
5. Add RBAC, structured audit events, request IDs and safe errors.
6. Add API contract/integration tests, dependency scanning and release notes.
7. Add model/data cards, threat model, privacy controls and operational runbook.

Acceptance: clean local setup; repeatable CI; versioned evaluation set; paired retrieval evidence; clinical safety limits remain explicit. Learned embeddings, independent held-out validation and clinical review remain gaps.

## Workstream 2 — Offline-first Android field workflow
**Priority:** Critical gap.  
**Status:** Android reference implementation committed under `project-36-android/`. The Android workflow completed JVM unit tests, debug APK assembly, APK verification and artifact upload successfully. The first emulator attempt failed at infrastructure startup: the Android 35 emulator never appeared as an ADB device and timed out before instrumentation began. A retry now targets Android 34 with 4 GB emulator memory. End-to-end Android-to-Project 42 validation remains unverified until that run completes. Build success is not field-readiness evidence. See its README for implemented behavior and remaining validation gaps.  
**Project 36:** Offline-First Community Health Worker Workflow.

Core demonstration:
- Android app with synthetic HEW task flows.
- Encrypted local persistence and schema migrations.
- Durable outbox and background sync.
- Idempotency and conflict resolution.
- User roles and audit history.
- Localization framework for Amharic/Afaan Oromo/Tigrinya; translations only after qualified review.
- Supervisor review and field feedback loop.

Evidence: architecture/threat model, Android unit/UI tests, airplane-mode/interrupted-sync tests, duplicate/replay and conflict tests, accessibility checklist and device/performance notes.

Acceptance: core workflow works offline; app restart preserves unsynced data; sync resumes safely; duplicate submissions do not duplicate server records; conflicts are reviewable and never silently overwritten.

## Workstream 3 — Interoperability and health data exchange
**Priority:** Critical gap.  
**Status:** Project 37's synthetic interoperability sandbox includes lightweight FHIR checks, narrow HL7 v2 parsing, DHIS2 payload-shape checks, a simulated eCHIS contract, and an exact-match four-entry local-code-to-LOINC demonstration crosswalk exposed through an API. These additions do not constitute official FHIR conformance or national terminology approval; see README for boundaries.

Core demonstration:
- Expand lightweight FHIR checks to validation against selected official profiles.
- Grow terminology mapping only through approved, versioned value sets with clinical review and provenance; retain explicit unmapped outcomes.
- HL7 v2 parsing/mapping for a scoped use case.
- DHIS2 metadata and aggregate exchange against local/authorized sandbox.
- Simulated eCHIS contract with synthetic payloads until approved access exists.
- OpenHIM-style mediation, routing, audit and reconciliation.
- Data dictionary, terminology mapping and error catalogue.

Evidence: versioned API contracts, FHIR validation report, contract/negative tests, mapping/reconciliation report, synthetic payloads and prerequisites for real integration.

Acceptance: valid/invalid messages distinguished; mapping errors traceable; retries idempotent; reconciliation detects missing/duplicate/rejected records; no claim of live MoH/eCHIS integration without authorization.

## Workstream 4 — Public-health data science and analytics
**Priority:** High.  
**Status:** Initial Project 38 implementation committed under `project-38-public-health-analytics/` and `project_38_public_health_analytics/`. It generates synthetic aggregate indicators, validates/loads data into SQLite, aggregates regional series and evaluates a time-aware moving-average baseline. See its README for scope and limitations.

**Project 38:** Public Health Data Engineering & Analytics Lab.

Core demonstration:
- Synthetic aggregate maternal/newborn/child-health, immunization and programme indicators.
- Reproducible ETL and data quality checks.
- Exploratory analysis, trend/seasonality and anomaly detection.
- Forecasting/classification on synthetic aggregate data with baseline.
- Time-aware split, leakage controls and error analysis.
- Subgroup performance, calibration and fairness limitations.
- Power BI-compatible output or reproducible dashboard.

Evidence: synthetic data generator, SQL/Python pipeline, data dictionary, data-quality report, reproducible notebook/script, model card and evaluation report.

Acceptance: pipeline rebuilds; data-quality failures detected; results compared fairly with baseline; no patient-level diagnosis or treatment prediction; results reproducible.

## Workstream 5 — AI quality, safety and governance control plane
**Priority:** High for senior-level AI governance and release oversight.
**Status:** Initial Project 39 synthetic reference implementation committed under `project_39_ai_governance/`. It evaluates model-quality, abstention, data-quality, lineage, incident, versioning and ownership controls; emits a machine-readable report; and preserves mandatory human approvals. See `docs/PROJECT39_AI_GOVERNANCE.md`.

Next: integrate schema-validated Project 35 evaluation evidence, signed provenance, subgroup/multilingual evaluation, RBAC, durable audit storage and explicit approval workflow. No production system integration or clinical validation is claimed.

Acceptance: evidence is versioned and traceable; thresholds are approved by accountable domain owners; failures block progression; a passing automated report never bypasses human clinical/programme, security/privacy and technical review.

## Workstream 6 — Extension Essentials / learning platform operations
**Priority:** Medium.  
**Proposed extension (project number intentionally unassigned):** Digital Learning Platform Integration and Operations. Project 39 is already the AI Quality, Safety & Governance Control Plane; do not reuse its number.

Core demonstration: learning content/competency metadata, simulated OppiaMobile/Moodle integration, enrollment/progress/completion events, ToT plan, hosting/backup/upgrade/migration runbook.

Acceptance: demonstrate platform integration via mock APIs or local sandbox; do not claim production administration without actual experience; include facilitator guide, learner assessment and training evaluation.

## Workstream 7 — Senior technical product leadership evidence pack
**Priority:** High.  
**Artifacts:** `docs/product-delivery/`.

Deliverables:
- Product vision and problem statement.
- Stakeholder map and RACI.
- HEW journey map and workflow requirements.
- Product roadmap and release milestones.
- Jira-ready epics, stories and acceptance criteria.
- Two-sprint example, definition of ready/done and ceremony cadence.
- Code review and branching standards.
- QA/UAT plan, test traceability and defect severity model.
- Release, rollback and incident runbooks.
- ToT curriculum and field feedback loop.
- Government/partner coordination plan.
- Sample grant concept-note technical annex and donor-facing architecture narrative, clearly labeled as a sample.

Acceptance: coherent delivery package; simulations labeled as such; no unsupported claims about past leadership or funding.

## Sequence

| Sequence | Deliverable | Rationale |
|---|---|---|
| 1 | Portfolio hub and requirement traceability | Complete map before more code |
| 2 | Project 35 evaluation, safety and integration hardening | Improve existing reference application |
| 3 | Project 36 offline-first Android | Closes a major technical gap |
| 4 | Project 37 interoperability sandbox hardening | Connects EPHI experience to executable evidence |
| 5 | Project 38 data science and ML | Demonstrates full data lifecycle beyond LLMs |
| 6 | Project 39 AI governance control plane | Makes AI quality, risk and release oversight inspectable |
| 7 | Delivery/ToT and learning-platform pack | Demonstrates senior product leadership and capacity building |

## Definition of success

A reviewer can understand role fit within five minutes; trace every major requirement to professional experience, runnable demo or visible gap; run core demonstrations; inspect meaningful tests/evaluation; see limitations clearly; distinguish professional achievements from portfolio experiments; and discuss architecture, delivery, quality, interoperability and governance at senior-manager level.


## Workstream 8 — Integrated workflow resilience and recovery
**Status:** Implemented and CI-verified on 16 December 2026.

Project 51 runs deterministic preflight validation before durable sync writes; uses bounded downstream request timeouts; exposes injectable ASGI dependencies for fault testing; returns explicit failed/partial-failure stage traces; and demonstrates safe replay after a transient Project 48 outage. A payload-free SQLite execution ledger now persists run identity, request fingerprint, attempt number, stage history and completion state across app reconstruction, with authenticated run lookup. Per-run SHA-256 chaining, append-only triggers and an authenticated integrity endpoint detect record alteration; CI explicitly tests tampering.

**Verification:** commit `2f9e628b4b3d59c99c6ee5378d3f476aa1d09ba2` passed 135 repository tests, including 20 Project 51 tests. The non-root Docker build, container HTTP workflow, authenticated ledger lookup and hash-chain integrity check also passed. See [Project 51 workflow](../project_51_end_to_end_workflow/README.md), [repository CI](https://github.com/DJM2050/digital-health-ai-projects/actions/runs/49736221248) and [container integration plus artifact](https://github.com/DJM2050/digital-health-ai-projects/actions/runs/49736221189).

**Remaining boundary:** this is an in-process ASGI reference architecture with a durable execution journal, not a distributed workflow engine. Distributed transactions, automatic retry/backoff, circuit breaking, multi-instance coordination, production tracing and live health-system connections remain out of scope. Project 36 remains WAITING until the Android emulator/device integration stage is verified; it must not be marked complete based only on APK build or unit tests.


## Workstream 9 — Projects 24–34 integrated extension

Projects 24–34 have been committed as a coherent extension covering geospatial service coverage, governed model access, RAG evaluation, low-resource adaptation, speech integration, AI red-teaming, privacy/threat modelling, supply-chain evidence, local backup/restore, field-scenario QA and ToT/LMS adapter boundaries. Each project has its own README, executable core or integration contract, tests and deterministic benchmark where applicable. The root CI workflow now includes their test suites and evidence artifacts.

**Validation boundaries:** PEFT training requires an explicitly selected local model and permission-cleared corpus; ASR/TTS requires a separately configured engine; no live LMS or health-system integration is claimed. Project 31's basic SBOM/secret-pattern utilities are not a full DevSecOps toolchain. Project 33 scenarios do not replace real device/field UAT. Project 32's SQLite restore test does not establish enterprise disaster recovery.
