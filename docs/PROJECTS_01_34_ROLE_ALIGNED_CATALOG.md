# Projects 01–34 — Digital Health Product & Delivery Engineering Series

**Programme:** Senior Manager, Digital Health (Ethiopia) portfolio extension  
**Purpose:** Add role-specific engineering and delivery evidence before the existing Projects 35–51.  
**Current status:** Projects 01–34 have committed implementation or evidence packs. The full repository CI, Qdrant integration, Project 51 containerized integration and supply-chain advisory scan passed on the assurance baseline commit in [CI run 50057338644](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50057338644), [Project 51 run 50057338679](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50057338679) and [security run 50057338680](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50057338680). Project 01 remains a discovery/evidence pack rather than a deployed application. Project 36 Android emulator/device end-to-end validation remains WAITING. Synthetic reference implementations do not imply production, clinical or institutional validation. See the [portfolio-wide assurance and release-readiness report](PORTFOLIO_ASSURANCE_AND_RELEASE_READINESS.md).

## Design rules

1. Build on the existing Projects 35–51 rather than recreate them.
2. Prefer one integrated, testable product capability per project over superficial repository count.
3. Use synthetic data, locally generated fixtures and public specifications. Do not require employer credentials, patient data or private government endpoints.
4. Label eCHIS and DHIS2 integrations as simulated until an authorized sandbox is used.
5. Do not present AI prototypes as clinical decision support. Clinical content and workflow require qualified review before any real use.
6. Every implementation should include a README, architecture, threat/privacy considerations, tests, demo data, reproducible run instructions and explicit limitations.
7. A project is “verified” only when the relevant automated tests and CI run pass. A design document alone is not an implementation.

## Programme map

| ID | Project | Main role capability | Planned deliverable / acceptance evidence | Dependency / relationship | Status |
|---|---|---|---|---|---|
| 01 | HEW Assist Product Discovery & Workflow Workbench | Product discovery, requirements, stakeholder alignment | Product charter, HEW personas, service blueprint, workflow maps, prioritized backlog, acceptance criteria and traceability | Foundation for 02–08 and 12–13 | **Evidence pack started** |
| 02 | HEW Task & Encounter Workflow Engine | Frontline digital product engineering | SQLite-backed state machine, role-scoped transitions, save/resume, optimistic concurrency, idempotency, audit and API tests | 01, 36, 42 | **Implemented — CI passed** |
| 03 | Maternal & Newborn Continuity Workflow Simulator | Digital-health workflow design | Synthetic milestone timeline, referral lifecycle, role boundaries, idempotent events, hash-chain audit and API tests | 01–02, 37 | **Implemented — CI passed** |
| 04 | Child Health & Integrated Community Case Workflow | HEP/HEW workflow coverage | Synthetic child-health case lifecycle, human-entered escalation, facility handoff, follow-up, role controls, idempotent audit and API tests | 01–02, 13 | **Implemented — CI passed** |
| 05 | Immunization Session & Defaulter Follow-up | Programme workflow and analytics | Approved-profile metadata, session planning, synthetic booking, attendance, missed-visit work queue and aggregate indicators | 02, 23 | **Implemented — CI passed** |
| 06 | Referral & Counter-Referral Coordination | Cross-facility workflow | Cross-system referral identity, destination acknowledgement, counter-referral, overdue queue, reconciliation and hash-chain audit | 02–03, 14–18 | **Implemented — CI passed** |
| 07 | Supervisor Field Operations Console | Supervisor experience and operational oversight | Team workload, sync status, overdue follow-up and exception queue using synthetic records | 02, 06, 20, 23, 40 | **Implemented — CI passed** |
| 08 | Offline Knowledge & Job-Aid Distribution | Low-connectivity access | Signed/versioned content bundles, integrity checks, expiry and offline update workflow | 36, 44 | **Implemented — CI passed** |
| 09 | Android Device Trust & Secure Session Lifecycle | Mobile security | Device enrollment, external attestation boundary, device-bound sessions, refresh-token rotation/replay detection, logout, key rotation and lost-device revocation tests | 36, 42, 30 | **Implemented — CI passed** |
| 10 | Multilingual Health Content Governance Studio | Amharic/Afaan Oromoo content quality | Versioned source content, independent source/translation review, glossary governance, publication gates and audit history | 44, 12 | **Implemented — CI passed** |
| 11 | Low-Resource Speech Accessibility Lab | Voice and accessibility | Unicode-aware WER/CER, per-language ASR scorecards, TTS service metadata evaluation, reproducible synthetic benchmark and evaluation protocol | 10, 27, 44 | **Implemented — CI passed** |
| 12 | Clinical Content Versioning & Approval Registry | Content governance | Immutable release snapshots, provenance, independent approval, effective-date scheduling, retirement and audited rollback | 01, 10, 13 | **Implemented — CI passed** |
| 13 | Clinical Safety & Hazard Analysis Workbench | Clinical governance and risk | Structured hazard log, 5×5 illustrative risk matrix, independent control verification, risk acceptance gates, closure and hash-linked audit | 01, 03–06, 12 | **Implemented — CI passed** |
| 14 | FHIR R4 Profile Validation Lab | Interoperability | Versioned local profile pack, selected FHIR R4 cardinality/type/code/reference checks, positive/negative fixtures and reproducible report | 37 | **Implemented — CI passed** |
| 15 | HL7 v2-to-FHIR Mapping & Reconciliation | Interoperability engineering | Versioned ADT/ORU mapping, field-level provenance, deterministic resource IDs, idempotent reconciliation, error queue and synthetic mapping tests | 14, 37 | **Implemented — CI passed** |
| 16 | DHIS2 Metadata & Aggregate Exchange Sandbox | National reporting interoperability | Versioned mock metadata, aggregate validation, idempotent import, export, reconciliation and synthetic exchange evidence | 37–38 | **Implemented — CI passed** |
| 17 | eCHIS Contract & Conformance Simulator | eCHIS integration | Versioned mock contracts, compatibility analysis, strict validation, idempotent ingestion, quarantine and synthetic contract evidence | 37, 41 | **Implemented — CI passed** |
| 18 | OpenHIM-Style Mediation & Routing Lab | Integration architecture | Adapter-isolated routing, correlation propagation, idempotent dispatch, bounded retry, dead-letter handling and synthetic evidence | 14–17, 41 | **Implemented — CI passed** |
| 19 | Health Terminology Mapping & Value-Set Service | Semantic interoperability | Versioned local maps, exact/ambiguous/unmapped resolution, human review queue and synthetic evidence | 14–17, 37 | **Implemented — CI passed** |
| 20 | Health Data Quality & Lineage Observatory | Data governance | Downstream quality scorecard, versioned rules, field-level lineage declarations, anomaly findings and human review API over Project 38 ETL evidence | 38, 39, 49 | **Implemented — CI passed** |
| 21 | Public-Health Data Lakehouse & ETL Pipeline | Data engineering | Immutable raw batch capture, strict versioned contract, Project 38 validated SQLite layer, curated regional/monthly aggregates, checksums, lineage manifest and idempotent replay | 20, 38 | **Implemented — CI passed** |
| 22 | Public-Health Forecasting & Model Comparison Lab | Data science / ML | Last-value, linear-trend and seasonal-naive comparisons; temporal train/validation/test split; walk-forward evaluation; empirical uncertainty bands; regional/indicator diagnostics and model card | 21, 43 | **Implemented — CI passed** |
| 23 | Health Programme Indicator & Cohort Analytics | Monitoring and evaluation | Versioned synthetic indicator definition, cohort inclusion/follow-up windows, deduplication, ratio-of-sums, region/facility disaggregation, small-cell suppression, reproducible scorecard and API | 20–22, 49 | Implemented — CI passed |
| 24 | Geographic Equity & Service Coverage Analytics | Public-health analytics | Haversine nearest-facility distance, population-weighted regional coverage and scenario uncertainty | 21, 23 | Implemented — CI passed |
| 25 | Governed AI Model Gateway for Health Knowledge | AI architecture | Role/task allowlisting, fail-closed authentication, sliding-window limits, prompt fingerprinting and deterministic local stub | 35, 39 | Implemented — CI passed |
| 26 | Evidence-Grounded Health RAG Evaluation Suite | LLM/NLP quality | Synthetic test cases, Recall/MRR/citation-ID precision and abstention metrics; independent reviewer adjudication remains outstanding | 35, 44, 12 | Implemented — CI passed |
| 27 | Low-Resource Language Model Adaptation Lab | Fine-tuning / NLP | Permission-gated corpus preparation, content-hash holdout, optional local-only LoRA launcher and model card; no training run claimed | 10–11, 26 | Implemented — CI passed |
| 28 | Multilingual Speech-to-Text & Text-to-Speech Pipeline | Local-language AI | ASR/TTS adapter boundary, script-profile hint, WER/CER evaluation and fail-closed fallback; no engine execution | 11, 27 | Implemented — CI passed |
| 29 | Health AI Red-Team & Prompt-Injection Test Harness | AI security | Rule-based instruction-override, secret-exfiltration, tool-injection and clinical-overreach regression corpus | 25–28, 39 | Implemented — CI passed |
| 30 | Health Data Privacy & Threat-Modelling Lab | Privacy/security governance | Data-flow inventory, DPIA-style assessment, threat model, retention and incident playbook using synthetic architecture | 02, 09, 14–18, 25 | Implemented — CI passed |
| 31 | Digital Health DevSecOps Supply-Chain Pipeline | Secure delivery | CycloneDX dependency inventory, basic secret-pattern scan and advisory Bandit/pip-audit workflow; scans are non-blocking | 02–30, 35–51 | Implemented — CI passed |
| 32 | Sovereign / On-Prem Digital Health Deployment & DR Lab | Infrastructure and operations | SQLite online backup, separate-target restore, integrity and checksum verification; no sovereign deployment/RPO-RTO claim | 31, 35, 41, 42, 45–48 | Implemented — CI passed |
| 33 | End-to-End QA, UAT & Field Simulation Harness | QA leadership | Field-scenario contract harness, QA/UAT strategy, defect severity and release exit gates; physical UAT not performed | 02–32, 36–51 | Implemented — CI passed |
| 34 | HEW Training, ToT & Learning Platform Integration | Capacity building and adoption | Facilitator guide, modular curriculum, assessments, train-back, completion analytics and Moodle/OppiaMobile adapter boundary | 01–13, 44, 49 | Implemented — CI passed |

## Delivery waves

### Wave A — Product and frontline workflow foundation
Projects 01–09. Establish user needs, workflow semantics, mobile task lifecycle, referral and offline/device trust.

### Wave B — Content, clinical safety and interoperability
Projects 10–19. Establish language/content approval, clinical governance and verifiable exchange contracts.

### Wave C — Data, analytics and AI assurance
Projects 20–29. Build governed data pipelines, public-health analytics and health-specific AI quality/security controls.

### Wave D — Secure delivery, deployment and adoption
Projects 30–34. Complete privacy/security assurance, deployment/DR, QA/UAT and training/adoption evidence.

## Definition of done for each project

- Clear user/problem statement and role requirement mapping.
- Architecture and data-flow diagram with trust boundaries.
- Synthetic data and reproducible local setup.
- Unit tests plus appropriate API, contract, integration or UI tests.
- Negative tests for invalid input, unauthorized access and failure conditions.
- Security/privacy and accessibility considerations.
- Demo script and sample output.
- README describing implemented behavior, validation result and limitations.
- CI result linked to the exact commit.
- No production, clinical, government integration or patient-outcome claim without independent evidence.

## Priority order

The highest-value first sequence is **01 → 02 → 08 → 09 → 14 → 16 → 20 → 26 → 29 → 30 → 33 → 34**. This sequence strengthens product discovery, field workflow, offline reliability, interoperability, data quality, AI assurance, security and adoption before expanding lower-priority demonstrations.

## Relationship to Projects 35–51

Projects 01–34 add role-specific product, workflow, interoperability, security, data, AI evaluation and adoption evidence. Projects 35–51 remain the existing AI assistant, Android reference app, interoperability sandbox, analytics, governance, operations, incident intelligence and integrated workflow series. Shared components should be reused; duplicated implementations should be avoided.

## Evidence and claim boundary

This catalogue describes intended engineering work. A planned project is not a completed project, and a synthetic reference implementation is not a deployed health service. Clinical workflows, language content, interoperability profiles and security controls require domain-expert and authorized stakeholder review before operational use.
