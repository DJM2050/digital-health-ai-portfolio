# Digital Health, AI & Engineering Leadership Portfolio


> **BARI Technologies** · *Technology That Moves Business Forward.*  
> This is BARI Technologies' digital-health engineering showcase. It remains a distinct sector portfolio with its own clinical-safety, interoperability and evidence boundaries; the corporate master brand and shared design standards are maintained in the [BARI Technologies AI/ML portfolio](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0).

<p align="center"><img src="assets/digital-health-banner.svg" alt="Digital Health AI and interoperability engineering portfolio banner" width="100%"/></p>

**Dereje Mitiku Jara | Technology Strategy, Digital Health, AI/ML & Engineering Leadership**

A practical engineering and leadership evidence portfolio connecting digital-health architecture, AI/ML, data science, interoperability, offline-first mobile engineering, platform operations, software assurance and Ethiopia health-system experience.

The portfolio is designed to demonstrate how an AI-enabled frontline health application can be designed, built, integrated, tested, governed and operated in low-connectivity environments. It combines professional experience evidence with independently inspectable software demonstrations.

> **Evidence before claims.** This repository distinguishes professional experience from runnable portfolio demonstrations and planned capabilities. Passing automated tests does not establish clinical safety, field readiness, production deployment or health impact.


## Digital health safety & interoperability architecture

<p align="center"><img src="assets/diagrams/digital-health-safe-interoperability.svg" alt="Offline-first frontline health workflow with encrypted local persistence, sync reconciliation, eCHIS, DHIS2, FHIR and HL7 interoperability, evidence-grounded AI services and human clinical oversight" width="100%"/></p>

The reference design makes offline operation, interoperability boundaries, privacy controls and human decision authority explicit. AI outputs are advisory; clinical decisions remain with authorized health workers and clinicians. Synthetic demonstrations do not establish clinical validation, regulatory approval or field deployment.

## Executive snapshot

| Capability area | Evidence in this repository |
|---|---|
| Digital-health application engineering | FastAPI reference assistant, synthetic health knowledge content, evaluation and safety boundaries |
| AI/ML and data science | Retrieval evaluation, operational ML lifecycle, drift diagnostics, synthetic public-health ETL and programme analytics |
| Interoperability | Selected FHIR R4 structural checks, narrow HL7 v2 parsing, DHIS2 payload validation and a simulated eCHIS contract |
| Offline-first engineering | Kotlin Android reference app, encrypted local payloads, Room persistence and sync outbox; emulator runtime acceptance deferred |
| Platform and integration engineering | Role-protected gateway, durable sync API, request correlation, audit metadata and service metrics |
| Reliability and operations | SLI/SLO assessment, incident lifecycle, evidence-grounded incident analysis and integrated recovery workflows |
| Responsible AI and governance | Quality controls, abstention, evidence lineage boundaries, human approvals and model release gates |
| Technical and programme leadership | Requirement traceability, architecture, delivery playbook, validation standard and implementation roadmap |

## Start here: reviewer path

For a hiring manager, technical reviewer or delivery partner, the recommended sequence is:

1. **[Role requirement traceability](docs/ROLE_REQUIREMENTS_TRACEABILITY.md)** — map role requirements to professional experience, project evidence and remaining gaps.
2. **[Ethiopian local-language health AI validation protocol](docs/ETHIOPIAN_LOCAL_LANGUAGE_HEALTH_AI_VALIDATION_PROTOCOL.md)** — Amharic and Afaan Oromoo NLP/speech evaluation, native-speaker contribution, independent review and local deployment requirements.
4. **[Portfolio architecture](docs/PORTFOLIO_ARCHITECTURE.md)** — understand the target system and how the demonstrations fit together.
5. **[Projects 01–34 master catalogue](docs/PROJECTS_01_34_ROLE_ALIGNED_CATALOG.md)** — review the new role-aligned engineering programme and its implementation status.
6. **[Portfolio-wide assurance and release readiness](docs/PORTFOLIO_ASSURANCE_AND_RELEASE_READINESS.md)** — inspect verified CI evidence, cross-project status, critical open gates and production-readiness boundaries.
7. **[Project 01 product-discovery pack](project_01_hew_product_discovery/README.md)** — inspect the initial HEW workflow and requirements evidence.
8. **[Project 02 workflow engine](project_02_hew_task_workflow/README.md)** — inspect the executable state machine, API, audit trail and test suite.
9. **[Project 03 maternal and newborn continuity simulator](project_03_mnh_continuity/README.md)** — inspect synthetic care milestones, referral handoffs and event integrity.
10. **[Project 04 child-health workflow](project_04_child_health/README.md)** — inspect synthetic case coordination, human-entered escalation, facility handoff and follow-up.
11. **[Project 05 immunization session operations](project_05_immunization_ops/README.md)** — inspect approved-profile configuration, session capacity, attendance and missed-visit follow-up.
12. **[Project 06 referral coordination](project_06_referral_coordination/README.md)** — inspect cross-facility referral acknowledgement, counter-referral, overdue queues and reconciliation.
13. **[Project 07 supervisor field operations console](project_07_supervisor_console/README.md)** — inspect workload aggregation, overdue task/referral queues, sync metadata, exception handling and snapshot validation.
14. **[Project 51 end-to-end workflow](project_51_end_to_end_workflow/README.md)** — inspect the integrated workflow, resilience, execution ledger and integrity controls.
15. **[Project 23 indicator and cohort analytics](project_23_indicator_analytics/README.md)** — inspect governed synthetic definitions, cohort windows, denominator logic, suppression and reproducibility.
16. **[Projects 35–38](#core-digital-health-engineering)** — review the application, mobile, interoperability and data foundations.
17. **[Projects 39–50](#integrated-platform-assurance-and-programme-intelligence)** — inspect governance, operations, ML and programme intelligence.
18. **[Professional experience evidence](docs/PROFESSIONAL_EXPERIENCE_EVIDENCE.md)** — separate employment experience from repository-authored demonstrations.
19. **[Evidence and validation standard](docs/EVIDENCE_AND_VALIDATION_STANDARD.md)** — review what each test or demonstration does and does not prove.

## New role-aligned engineering series: Projects 01–34

A new 34-project programme extends the portfolio with frontline product discovery, HEW workflows, offline delivery, content governance, clinical safety, interoperability, public-health data engineering, multilingual AI, privacy, DevSecOps, deployment, QA/UAT and training.

- **[Projects 01–34 master catalogue](docs/PROJECTS_01_34_ROLE_ALIGNED_CATALOG.md)** — scope, role capability, dependencies, acceptance evidence, delivery waves and status for every project.
- **[Project 01 — HEW Assist Product Discovery & Workflow Workbench](project_01_hew_product_discovery/README.md)** — initial product charter, stakeholder map, illustrative service blueprint, 12 traceable requirements, non-functional requirements, delivery increments, risks and definition of done.
- **[Project 02 — HEW Task & Encounter Workflow Engine](project_02_hew_task_workflow/README.md)** — runnable SQLite-backed workflow engine, FastAPI endpoints, role-boundary enforcement, optimistic concurrency, idempotent transitions and metadata-only audit trail.
- **[Project 03 — Maternal & Newborn Continuity Workflow Simulator](project_03_mnh_continuity/README.md)** — synthetic continuity event tracking, referral handoffs, role-constrained status transitions and hash-chain audit integrity.
- **[Project 04 — Child Health & Integrated Community Case Workflow](project_04_child_health/README.md)** — synthetic child-health case lifecycle, human-entered escalation request, facility handoff, follow-up and tamper-evident audit.
- **[Project 05 — Immunization Session & Defaulter Follow-up Operations](project_05_immunization_ops/README.md)** — schedule-profile governance metadata, session capacity, synthetic appointment booking, attendance and missed-visit work queue.
- **[Project 06 — Referral & Counter-Referral Coordination](project_06_referral_coordination/README.md)** — cross-facility referral identity, destination acknowledgement, counter-referral, overdue queue and reconciliation ledger.
- **[Project 07 — Supervisor Field Operations Console](project_07_supervisor_console/README.md)** — team workload, overdue follow-up, device sync metadata, operational exceptions, API and normalized snapshot contract.
- **[Project 08 — Offline Knowledge & Job-Aid Distribution](project_08_offline_knowledge/README.md)** — signed content bundles, integrity verification, expiry, key rotation and rollback protection.
- **[Project 09 — Android Device Trust & Secure Session Lifecycle](project_09_device_trust/README.md)** — device enrollment, external attestation boundary, bound sessions, refresh-token replay detection, lost-device revocation and key rotation.
- **[Project 10 — Multilingual Health Content Governance Studio](project_10_content_governance/README.md)** — versioned source content, independent language review, glossary governance, publication gates and audit history.
- **[Project 11 — Low-Resource Speech Accessibility Lab](project_11_speech_accessibility/README.md)** — multilingual ASR WER/CER scoring, TTS service metadata evaluation, synthetic benchmark fixtures and native-speaker evaluation protocol.
- **[Project 12 — Clinical Content Versioning & Approval Registry](project_12_clinical_content_registry/README.md)** — immutable content releases, independent approval, effective-date scheduling, retirement and audited rollback.
- **[Project 13 — Clinical Safety & Hazard Analysis Workbench](project_13_clinical_safety/README.md)** — hazard log, risk assessments, independent control verification, risk acceptance gates and audit integrity.
- **[Project 14 — FHIR R4 Profile Validation Lab](project_14_fhir_profiles/README.md)** — versioned profile pack, selected FHIR R4 constraints, positive/negative fixtures and validation report.
- **[Project 15 — HL7 v2-to-FHIR Mapping & Reconciliation Lab](project_15_hl7_fhir_mapping/README.md)** — versioned ADT/ORU mapping, field-level provenance, idempotent reconciliation and error queue.
- **[Project 16 — DHIS2 Metadata & Aggregate Exchange Sandbox](project_16_dhis2_exchange/README.md)** — versioned mock metadata, aggregate validation, idempotent import/export and reconciliation.
- **[Project 17 — eCHIS Contract & Conformance Simulator](project_17_echis_contracts/README.md)** — versioned mock contracts, compatibility analysis, strict validation, idempotent ingestion and quarantine.
- **[Project 18 — OpenHIM-Style Mediation & Routing Lab](project_18_mediation/README.md)** — adapter-isolated routing, correlation propagation, idempotent dispatch, bounded retries and dead-letter handling.
- **[Project 19 — Health Terminology Mapping & Value-Set Service](project_19_terminology/README.md)** — versioned local mappings, exact/ambiguous/unmapped resolution and human terminology review queue.
- **[Project 20 — Health Data Quality & Lineage Observatory](project_20_data_quality/README.md)** — downstream quality scorecards, versioned rules, field-level lineage declarations, anomaly findings and human review.
- **[Project 21 — Public-Health Data Lakehouse & ETL Pipeline](project_21_lakehouse/README.md)** — raw/validated/curated layers, versioned schema contract, Project 38 ETL reuse, SHA-256 manifests and idempotent batch ingestion.
- **[Project 22 — Public-Health Forecasting & Model Comparison Lab](project_22_forecasting/README.md)** — temporal baseline comparison, walk-forward validation, empirical prediction intervals and regional/indicator error diagnostics.
- **[Project 23 — Health Programme Indicator & Cohort Analytics](project_23_indicator_analytics/README.md)** — governed indicator definitions, cohort windows, denominator logic, disaggregation and reproducible scorecards.
- **[Project 24 — Geographic Equity & Service Coverage Analytics](project_24_geographic_coverage/README.md)** — synthetic geospatial coverage, nearest-facility distance and uncertainty-aware regional summaries.
- **[Project 25 — Governed AI Model Gateway for Health Knowledge](project_25_governed_model_gateway/README.md)** — fail-closed access policy, role/task allowlisting, rate limiting and provider boundary.
- **[Project 26 — Evidence-Grounded Health RAG Evaluation Suite](project_26_rag_evaluation/README.md)** — retrieval ranking, citation precision, abstention evaluation and reviewer adjudication boundary.
- **[Project 27 — Low-Resource Language Model Adaptation Lab](project_27_low_resource_adaptation/README.md)** — permission-gated corpus preparation, leakage-aware splits and optional local LoRA launcher.
- **[Project 28 — Multilingual Speech-to-Text & Text-to-Speech Pipeline](project_28_multilingual_speech_pipeline/README.md)** — ASR/TTS adapter boundary, language profiles and script-level evaluation.
- **[Project 29 — Health AI Red-Team & Prompt-Injection Test Harness](project_29_ai_redteam/README.md)** — adversarial prompt, tool-injection, secret-exfiltration and clinical-overreach regression tests.
- **[Project 30 — Health Data Privacy & Threat-Modelling Lab](project_30_privacy_threat_model/README.md)** — synthetic data-flow inventory, threat assessment, retention controls and incident response playbook.
- **[Project 31 — Digital Health DevSecOps Supply-Chain Pipeline](project_31_devsecops_supply_chain/README.md)** — SBOM generation and advisory security scans with documented non-blocking boundaries.
- **[Project 32 — Sovereign / On-Prem Digital Health Deployment & DR Lab](project_32_sovereign_deployment_dr/README.md)** — SQLite backup, isolated restore, integrity checks and recovery runbook.
- **[Project 33 — End-to-End QA, UAT & Field Simulation Harness](project_33_qa_field_simulation/README.md)** — field-scenario simulation, defect severity and release-exit gates.
- **[Project 34 — HEW Training, ToT & Learning Platform Integration](project_34_training_tot/README.md)** — facilitator curriculum, assessment, train-back and learning-platform adapter boundary.

**Status discipline:** Projects 01–34 now have committed implementation or evidence packs. Projects 02–34 passed the full repository test suite and Qdrant integration in [CI run 50054115863](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50054115863); the advisory-scan job passed in [run 50054329783](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50054329783). Project 01 is a product-discovery and requirements evidence pack, not a deployed application. Project 27 includes an optional LoRA training launcher, but no model training run is claimed. Project 28 defines speech-engine adapters and evaluation but does not claim a live ASR/TTS engine execution. Project 31's security scans are advisory/non-blocking. Project 33 is a field-scenario simulation, not physical field UAT. Project 34 is a training and learning-platform integration reference, not a deployed national training system. All synthetic demonstrations require appropriate stakeholder, security, clinical and operational validation before real-world use. The series reuses Projects 35–51 and does not represent portfolio code as employer or government deployments.

The 34 projects are organized into four delivery waves: (A) frontline product and workflow foundation, (B) content/clinical safety/interoperability, (C) data/analytics/AI assurance, and (D) security/deployment/quality/adoption.



## Applied Health AI/ML Engineering: Projects 52–64

A 13-project engineering extension with executable software baselines. Each project README distinguishes implemented code from model training, clinical validation and external integration that have not yet occurred.

- **[Projects 52–64 master catalogue](docs/PROJECTS_52_64_AI_ENGINEERING_CATALOG.md)** — programme structure and delivery gates.
- **[Open-source health AI benchmark](docs/OPEN_SOURCE_HEALTH_AI_BENCHMARK.md)** — comparison of ten core community projects plus specialist references, adopted patterns and remaining gaps.
- **[Project 52 — Clinical LLM Adaptation & Preference-Evaluation Lab](project_52_clinical_llm_finetune/README.md)** — Experiment validation, permission checks and local-only SFT handoff; no model training claimed.
- **[Project 53 — Ethiopian Low-Resource ASR Adaptation Lab](project_53_ethiopian_asr_finetune/README.md)** — WER/CER metrics, audio manifest checks and local CTC adapter; no fine-tuning claimed.
- **[Project 54 — Ethiopian Multilingual TTS Adaptation Lab](project_54_ethiopian_tts_finetune/README.md)** — Coqui local adapter and voice-consent gates; no TTS training claimed.
- **[Project 55 — Low-Latency Voice-to-Voice Health Interaction Lab](project_55_ambient_voice_to_voice_health/README.md)** — Consent-gated turn orchestration and incremental TTS frames; no full-duplex latency claim.
- **[Project 56 — Health AI Multimodal Data Engineering Pipeline](project_56_health_ml_data_pipeline/README.md)** — Permission/provenance manifest, duplicate detection and speaker-disjoint splits.
- **[Project 57 — Clinical AI Evaluation & Regression Harness](project_57_clinical_eval_harness/README.md)** — Cross-task safety/grounding regression; clinical accuracy not computed.
- **[Project 58 — AI Model Serving, MLOps & Deployment Operations Lab](project_58_model_deploy_ops/README.md)** — Local artifact checks, readiness API and hardened deployment examples; no inference backend claimed.
- **[Project 59 — HEP Assist-Style API & Application Orchestration Reference](project_59_hep_assist_api_orchestration/README.md)** — Role-scoped FastAPI orchestration, retrieved-document injection checks, citation gating, SQLite metadata audit and bounded request replay.
- **[Project 60 — Amharic & Afaan Oromoo Health Terminology Normalization Workbench](project_60_medical_terminology_normalizer/README.md)** — Unicode normalization, exact/ambiguous/unmapped handling and review gates.
- **[Project 61 — Sovereign AI Deployment & Government Readiness Blueprint](project_61_sovereign_ai_eaii_moh/README.md)** — Fail-closed deployment-control assessment, verified air-gap bundle builder and no-overwrite installer; no government deployment claimed.
- **[Project 62 — Clinical QA, Safety Guardrails & Human Oversight Test Lab](project_62_safety_guardrails_clinical_qa/README.md)** — Pattern-based safety routing and citation abstention; not clinically validated.
- **[Project 63 — Low-Resource Ethiopian Speech Benchmark & Research Toolkit](project_63_low_resource_speech_benchmarks/README.md)** — Language/dialect/condition WER/CER slices over synthetic text; no audio model result.
- **[Project 64 — eCHIS Interoperability Adapter & Contract Test Lab](project_64_echis_integration/README.md)** — Synthetic versioned event contract, idempotency and validation; no official endpoint.

**Status:** source modules, deterministic fixtures and project-level tests are present for Projects 52–64. GitHub Actions now runs their tests and benchmark reports in the main CI pipeline. Actual LLM/ASR/TTS training, representative audio/text corpora, full streaming inference, GPU serving, clinical reference-standard evaluation and authorized government/health-system integrations remain gated. Existing Projects 01–51 are retained.



## Portfolio at a glance

| Project / asset | What it demonstrates | Status and inspection |
|---|---|---|
| **35 — Digital Health AI Assistant** | FastAPI, grounded retrieval, synthetic FHIR fixtures, source attribution, abstention, safety checks and evaluation | Runnable reference implementation; [evaluation protocol](docs/PROJECT35_AI_EVALUATION.md) |
| **36 — Offline-first Android** | Kotlin, Room, encrypted local payloads, durable outbox, WorkManager and Project 42 sync contract | **Implementation milestone closed; runtime acceptance deferred:** APK/JVM build checks pass, but emulator instrumentation was cancelled and is not verified. [Project 36 README](project-36-android/README.md) |
| **37 — Interoperability sandbox** | Selected FHIR resource checks, narrow HL7 v2 ADT/ORU parsing, DHIS2 payload-shape validation and simulated eCHIS contract | Synthetic reference implementation; [Project 37 README](project-37-interoperability/README.md) |
| **38 — Public-health analytics** | Synthetic ETL, data validation, SQLite, regional aggregation and time-ordered baseline evaluation | Runnable aggregate-data demonstration; [Project 38 README](project-38-public-health-analytics/README.md) |
| **39 — AI governance** | Quality, abstention, data-quality, lineage, incident and human-approval controls | Synthetic governance control plane; [Project 39 README](project-39-ai-governance/README.md) |
| **40 — Assurance dashboard** | Consolidated AI evaluation, ETL, forecast and governance evidence | [Project 40 README](project_40_dashboard/README.md) |
| **41 — Platform gateway** | Role-protected API façade, interoperability checks, correlation, audit metadata and metrics | [Project 41 README](project_41_platform/README.md) |
| **42 — Offline sync service** | SQLite persistence, idempotency, optimistic concurrency, conflict handling and payload-free audit | [Project 42 README](project_42_sync_service/README.md) |
| **43 — Operational MLOps** | Synthetic classification, temporal holdout, subgroup diagnostics, PSI drift and human release gate | [Project 43 README](project_43_operational_mlops/README.md) · [Model card](project_43_operational_mlops/MODEL_CARD.md) |
| **44 — Multilingual assistant** | English, Amharic and Afaan Oromoo retrieval, source attribution, abstention and offline content integrity | [Project 44 README](project_44_multilingual_assistant/README.md) · [Content review](project_44_multilingual_assistant/CONTENT_REVIEW.md) |
| **45 — Observability** | Availability, HTTP error rates, latency percentiles, SLO checks and incident triage | [Project 45 README](project_45_observability/README.md) |
| **46 — Operations control plane** | Incident lifecycle, deduplication, telemetry intake, audit history and metrics | [Project 46 README](project_46_control_plane/README.md) |
| **47 — Incident intelligence** | Signal-linked investigation hypotheses and human-reviewed recommendations | [Project 47 README](project_47_incident_intelligence/README.md) |
| **48 — Integrated incident pipeline** | In-process telemetry-to-incident-to-analysis workflow, validation and idempotent replay | [Project 48 README](project_48_integrated_incident_pipeline/README.md) |
| **49 — Programme analytics** | Indicator scorecards, target-attainment bands, regional/facility summaries and reporting timeliness | [Project 49 README](project_49_programme_performance/README.md) |
| **50 — Executive programme intelligence** | Consolidated programme evidence, missing-evidence distinction and human decision boundaries | [Project 50 design](docs/PROJECT50_EXECUTIVE_INTELLIGENCE.md) |
| **51 — End-to-end workflow** | Correlated execution, preflight validation, bounded timeouts, partial failure, idempotent recovery and tamper-evident ledger | Latest Project 51 workflow passed on the current documentation commit; [Project 51 README](project_51_end_to_end_workflow/README.md) |

## Core digital-health engineering

### Project 35 — Digital Health AI Assistant

A runnable FastAPI reference implementation with:

- API-key authentication and versioned endpoints.
- Synthetic maternal, newborn, child-health and immunization knowledge content.
- Optional Qdrant sparse-vector retrieval with deterministic local lexical fallback.
- Source attribution, retrieval evaluation and abstention behavior.
- A narrow deterministic safety gate for selected unsafe request patterns.
- Synthetic FHIR R4 Patient and Observation fixtures.
- Explicit DHIS2/eCHIS adapter boundaries.
- Docker assets, Kubernetes starter manifests, automated tests and GitHub Actions.

**Retrieval implementation detail:** Qdrant uses deterministic token feature hashing for sparse vectors. It is not a learned embedding model or semantic vector encoder. If Qdrant is unavailable or not configured, retrieval falls back to the local lexical implementation.

**Evaluation boundary:** the benchmark is a small, hand-authored synthetic software regression set. Source-ID overlap does not prove semantic citation entailment. The safety gate is not a clinically validated classifier or comprehensive prompt-injection defense. The FHIR fixtures are not full profile-conformance tests, and the DHIS2/eCHIS adapters are stubs.

This project is not a medical device or clinical decision-support system. It must not be used to diagnose, triage, prescribe or make patient-care decisions.

See [Project 35 evaluation protocol](docs/PROJECT35_AI_EVALUATION.md).

### Project 36 — Offline-first Android workflow

The Kotlin Android reference application includes Room-backed local persistence, encrypted payload handling, an outbox, idempotency metadata and a WorkManager sync boundary. A real instrumentation test has been added to exercise encrypted local persistence across database close/reopen.

The latest Android workflow has completed SDK installation, started the isolated Project 42 sync service, and reached the emulator persistence/live-sync test step. The APK/JVM build job has passed, but the emulator integration job has not yet reported a final result. Therefore **Project 36 remains WAITING** and must not be described as end-to-end validated until that job completes successfully.

- [Project 36 implementation and status](project-36-android/README.md)
- [Android runtime validation record](project-36-android/ANDROID_RUNTIME_VALIDATION.md)
- [Sync contract](project-36-android/SYNC_CONTRACT.md)
- [GitHub Actions runs](https://github.com/DJM2050/digital-health-ai-portfolio/actions/workflows/project36-android.yml)

### Project 37 — Digital-health interoperability sandbox

A synthetic-data FastAPI sandbox with lightweight structural checks for selected FHIR R4 Patient/Observation resources, a narrow HL7 v2 ADT/ORU parser, DHIS2 aggregate payload-shape validation and a locally defined simulated eCHIS contract.

These checks are deliberately scoped. They are not official FHIR profile validation, full HL7 mapping, authenticated DHIS2 exchange, a national terminology service or a live eCHIS integration.

### Project 38 — Public-health data engineering and analytics

A deterministic synthetic pipeline that generates programme indicators for fictional facilities, validates and rejects invalid/duplicate records, persists accepted records in SQLite, aggregates monthly regional series and evaluates a rolling three-month baseline against a time-ordered holdout. Reported metrics include MAE, RMSE and WAPE by region and indicator.

This is an aggregate-data engineering and analytics demonstration, not a validated forecasting model, real DHIS2 feed, clinical prediction system or production dashboard.

## Integrated platform assurance and programme intelligence

Projects 39–51 extend the core demonstrations into an integrated view of governance, platform operations, reliability, incident management and programme performance.

| Project | Engineering contribution | Important boundary |
|---|---|---|
| **39 — AI governance** | Deterministic assessment of retrieval quality, abstention, data quality, lineage, incidents, versioning and accountable ownership; always retains human approval | Synthetic evidence only; unavailable field-level completeness and lineage controls fail conservatively |
| **40 — Assurance dashboard** | Local evidence viewer consolidating AI evaluation, data quality, forecast diagnostics and governance decisions | Demonstration dashboard, not a production BI deployment |
| **41 — Platform gateway** | Role-protected API façade for selected FHIR/HL7/DHIS2 checks, simulated eCHIS contract, request correlation, audit metadata and metrics | Synthetic service boundaries; not a national integration gateway |
| **42 — Sync ingestion** | Durable SQLite sync API, idempotent replay, optimistic version checks, HTTP 409 conflicts and payload-free audit metadata | Reference server contract; not a deployed national sync service |
| **43 — Operational MLOps** | Logistic-regression workflow, chronological holdout, subgroup diagnostics, PSI drift and human release gate | Synthetic nonclinical target; not a clinically validated predictive model |
| **44 — Multilingual assistant** | English/Amharic/Afaan Oromoo retrieval, source attribution, abstention and integrity-checked offline content | Translation/content requires qualified review; not a clinical translation service |
| **45 — Observability** | Synthetic availability, 5xx, latency percentile and SLO assessment with incident triage | Deterministic signals; no live telemetry or automated remediation |
| **46 — Operations control plane** | SQLite incident lifecycle, alert deduplication, idempotent intake, audit history and metrics | No production identity provider, live telemetry or automated remediation |
| **47 — Incident intelligence** | Separates observed signals from unconfirmed causes and proposes human-reviewed investigation steps | Deterministic synthetic analysis, not autonomous AIOps or validated root-cause analysis |
| **48 — Incident pipeline** | Connects Project 45 assessment to Project 46 ingestion/lifecycle and Project 47 analysis through in-process APIs | Synthetic in-process integration, not production service orchestration |
| **49 — Programme analytics** | Scorecards, target-attainment bands, regional/facility summaries and reporting completeness/delay measures | Descriptive analytics only; no causal, equity, funding or clinical conclusions |
| **50 — Executive intelligence** | Consolidates AI, data, ML, governance, operations, incident and programme evidence for executive review | Inputs are synthetic or explicitly supplied demonstration evidence |
| **51 — End-to-end workflow** | Correlated workflow across Projects 41/42/48/49/50; preflight checks, bounded timeouts, partial-failure reporting, idempotent recovery, durable execution ledger and SHA-256 event chain | In-process ASGI boundaries and synthetic data; not a distributed production workflow engine |

### Project 51 — Current verification

The latest Project 51 workflow on the current baseline commit `746dbb4732b93883da274abb4b01f625f201a8ad` completed successfully in [run 50376910409](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50376910409).

The workflow exercises the correlated end-to-end path and its resilience/integrity checks. The implementation includes a payload-free SQLite execution ledger, run/attempt history, request fingerprint binding, authenticated run inspection, a per-run SHA-256 event chain and append-only protections against event alteration.

- [Latest Project 51 workflow run](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/49787750264)
- [Project 51 implementation](project_51_end_to_end_workflow/README.md)

This result validates the automated workflow exercised by that run. It does not establish distributed transactions, production deployment, live DHIS2/eCHIS connectivity, clinical validation or field readiness.


## Projects 24–34 — Integrated digital-health delivery extensions

| Project | Implemented capability | Evidence boundary |
|---|---|---|
| [24 Geographic coverage](project_24_geographic_coverage/README.md) | Haversine nearest-facility distances, population-weighted regional coverage and uncertainty scenarios | Straight-line synthetic model; not road travel time or official equity analysis |
| [25 Governed model gateway](project_25_governed_model_gateway/README.md) | Role/task policy, fail-closed authentication, prompt hashing, request limits and local mock route | No external inference provider or clinical generation |
| [26 RAG evaluation](project_26_rag_evaluation/README.md) | Retrieval recall, MRR, citation-ID precision and abstention scoring | Synthetic authored cases; no independent clinical expert adjudication |
| [27 Low-resource adaptation](project_27_low_resource_adaptation/README.md) | Permission-gated corpus preparation, deduplication, deterministic holdout and optional local PEFT launcher | No bundled corpus, downloaded model or training result claimed |
| [28 Speech pipeline](project_28_multilingual_speech_pipeline/README.md) | ASR/TTS adapter boundary, WER/CER and fail-closed engine readiness | No audio engine execution or native-speaker validation |
| [29 AI red-team](project_29_ai_redteam/README.md) | Prompt-injection, exfiltration, tool-injection and clinical-overreach regression cases | Pattern-based harness; not adversarial robustness certification |
| [30 Privacy and threat model](project_30_privacy_threat_model/README.md) | Data-flow inventory, STRIDE threat prompts, privacy controls and governance questions | DPIA-style workshop aid; not legal advice or accepted risk assessment |
| [31 DevSecOps supply chain](project_31_devsecops_supply_chain/README.md) | CycloneDX dependency inventory and basic secret-pattern scan | Not full SAST, vulnerability, container or signed-provenance assurance |
| [32 Deployment and DR](project_32_sovereign_deployment_dr/README.md) | SQLite online backup, integrity check and SHA-256 verification | Local database exercise; no sovereign hosting or RPO/RTO proof |
| [33 QA/UAT field simulation](project_33_qa_field_simulation/README.md) | Offline, conflict, outage, privacy and low-connectivity scenario contracts | No physical field testing, device UAT or partner acceptance |
| [34 Training and ToT](project_34_training_tot/README.md) | Five-module curriculum, assessment scoring, LMS-neutral event mapping and adoption analytics | No live Moodle/OppiaMobile integration or training delivery |

## Companion AI/ML engineering portfolio

The companion [BARI AI/ML/Agentic Systems Portfolio](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0) contains 34 standalone engineering projects and 35 runnable demonstrations. Relevant clusters include:

- **RAG, NLP and knowledge systems:** Projects 19, 23 and 34.
- **Fine-tuning, model development and evaluation:** Projects 04, 20, 28, 30, 31 and 32.
- **MLOps, feature/data quality and lifecycle:** Projects 21, 22, 29 and 32.
- **Inference, deployment and platform integration:** Projects 06, 24 and 33.
- **Privacy, security and responsible AI:** Projects 08, 25 and 26.
- **Agentic workflows, QA and engineering governance:** Projects 01–05, 07, 09, 18 and 27.

The [project crosswalk](docs/PROJECT_CROSSWALK.md) maps these assets to digital-health capability areas. Existing AI/ML projects are reused as engineering evidence; they are not represented as prior digital-health deployments.

## Professional experience is separate from repository demonstrations

This portfolio maintains two distinct evidence streams:

**Professional experience** covers work performed at EPHI, Safaricom, BARI Technologies and other employers. It should be assessed through the professional experience register, CV details, references and appropriately sanitized artifacts.

**Portfolio demonstrations** are implementations authored for this repository using synthetic data, reference services and simulated endpoints. They demonstrate engineering methods and technical judgment; they are not evidence of a prior Ministry of Health deployment or a clinical outcome.

No patient-identifiable data, government credentials, employer source code or confidential operational information belongs in this repository.

See [Professional Experience Evidence](docs/PROFESSIONAL_EXPERIENCE_EVIDENCE.md).

## Leadership, delivery and governance artifacts

| Artifact | Purpose |
|---|---|
| [Role requirement traceability](docs/ROLE_REQUIREMENTS_TRACEABILITY.md) | Requirement-to-experience, project, proof and gap mapping |
| [Portfolio architecture](docs/PORTFOLIO_ARCHITECTURE.md) | Target architecture and component relationships |
| [Capability and skills index](docs/CAPABILITY_AND_SKILLS_INDEX.md) | AI, ML, data science, data engineering, NLP, backend, mobile, interoperability, cloud, DevSecOps, analytics and leadership evidence |
| [Project crosswalk](docs/PROJECT_CROSSWALK.md) | Mapping of companion AI/ML assets to digital-health capabilities |
| [Professional experience register](docs/PROFESSIONAL_EXPERIENCE_EVIDENCE.md) | Separation of actual work experience from portfolio code |
| [Evidence and validation standard](docs/EVIDENCE_AND_VALIDATION_STANDARD.md) | Test, safety, validation and claim boundaries |
| [Product delivery playbook](docs/PRODUCT_DELIVERY_PLAYBOOK.md) | Product charter, sprint planning, RACI, QA/UAT, release gates, ToT and partner communication |
| [Implementation roadmap](docs/IMPLEMENTATION_ROADMAP.md) | Prioritized work to close material evidence gaps |
| [Security guidance](docs/SECURITY.md) | Repository security and disclosure expectations |

## Role context

**Target role:** Senior Manager, Digital Health (Ethiopia) — Last Mile Health.

**Relevant focus areas:** HEP Assist and Extension Essentials; AI/mobile application engineering; Agile/Scrum leadership; QA/UAT; eCHIS/DHIS2 interoperability; offline-first Android; FHIR/HL7; cloud/platform operations; government and partner coordination; Training of Trainers; and grant/strategic communication.

**Application deadline stated in the vacancy materials:** 4 January 2027, 11:59 PM East Africa Time.

This repository is an evidence portfolio supporting role evaluation. It is not a substitute for an employer's technical, clinical, security, privacy or governance approval.

## Current verified baseline — 19 December 2026

Commit `746dbb4732b93883da274abb4b01f625f201a8ad` passed all four configured workflows: [repository CI](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50376910332), [Project 51 end-to-end integration](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50376910409), [Projects 52–64 integration](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50376910438) and [supply-chain security review](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50376910315). See the [portfolio-wide assurance and release-readiness record](docs/PORTFOLIO_ASSURANCE_AND_RELEASE_READINESS.md) for the precise scope and remaining acceptance gates.

## Validation and current status

- **Projects 24–34:** implemented and integrated. Full repository tests, API smoke checks and all 24–34 evidence benchmarks passed in [CI run 50054115863](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50054115863). The separate [Project 31 security review](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50054115772) also completed and uploaded its advisory scan reports. All data, scenarios and adapter examples are synthetic or local-only.
- **Project 07:** supervisor console tests, API smoke test and synthetic evidence generation passed in [CI run 49795503513](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/49795503513).\n- **Project 08:** offline bundle integrity, HMAC signature, key rotation, expiry, rollback protection and installation tests passed in [CI run 49798901648](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/49798901648).\n- **Project 51:** latest dedicated end-to-end workflow completed successfully on the commit linked above.
- **Project 36:** implementation milestone closed for the portfolio demonstration; APK build and JVM unit tests passed. Emulator persistence and live Project 42 sync runtime acceptance remain **deferred**; do not treat this as device-tested or field-ready.
- **Other projects:** consult the repository's [GitHub Actions history](https://github.com/DJM2050/digital-health-ai-portfolio/actions) and each project README for the exact checks and boundaries. Do not infer clinical validation or production readiness from CI.

## Repository

- **Source:** [DJM2050/digital-health-ai-portfolio](https://github.com/DJM2050/digital-health-ai-portfolio)
- **Actions:** [Workflow runs](https://github.com/DJM2050/digital-health-ai-portfolio/actions)
- **Companion AI/ML portfolio:** [BARI AI/ML/Agentic Systems Portfolio](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0)

---

*Built with a bias for evidence over hype: demonstrate the workflow, disclose the boundary, and make every claim inspectable.*
