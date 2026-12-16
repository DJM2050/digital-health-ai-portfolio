# Digital Health, AI & Engineering Leadership Portfolio

**Dereje Mitiku Jara | Senior Technology & Digital Health Engineering Leadership**

A role-specific evidence hub for the **Senior Manager, Digital Health (Ethiopia)** opportunity at Last Mile Health. This repository connects digital-health architecture, AI/ML, data science, interoperability, offline-first engineering, software quality, technical leadership and Ethiopia health-system experience.

**Evidence integrity:** this portfolio distinguishes (1) professional experience, (2) runnable synthetic/reference demonstrations, and (3) planned capabilities requiring implementation or validation. It does not claim that every capability has been deployed in a live clinical environment.

## Portfolio at a glance

| Evidence layer | What it demonstrates | Where to inspect |
|---|---|---|
| Digital-health reference application | Grounded public-health knowledge assistant, API, synthetic FHIR fixtures, DHIS2/eCHIS adapter boundaries and safety controls | [Project 35 source and run instructions](./) · [AI evaluation pack](docs/PROJECT35_AI_EVALUATION.md) |
| Offline-first mobile workflow | Initial Kotlin Android reference implementation with encrypted local payloads, Room outbox, WorkManager and sync contracts; **end-to-end emulator validation pending — Project 36 remains WAITING** | [Project 36 status and evidence](project-36-android/README.md) |
| Interoperability sandbox | Lightweight FHIR resource checks, narrow HL7 v2 parser, DHIS2 payload validation and simulated eCHIS contract | [Project 37 sandbox](project-37-interoperability/README.md) |
| AI quality and governance | Synthetic release-control assessment covering model quality, abstention, data quality, lineage, incidents, versioning and human approvals | [Project 39 governance control plane](project-39-ai-governance/README.md) · [Governance design](docs/PROJECT39_AI_GOVERNANCE.md) · [Integrated evidence flow](docs/PROJECT35_38_39_EVIDENCE_INTEGRATION.md) |
| Project 40 dashboard | Consolidated AI evaluation, ETL quality, forecast-baseline diagnostics and governance control status | [Engineering & Assurance Dashboard](project_40_dashboard/README.md) |
| Project 41 platform gateway | Role-based API access, interoperability validation façade, request correlation, audit events and service metrics | [Platform Integration Gateway](project_41_platform/README.md) |
| Project 51 end-to-end workflow | Integrated synthetic workflow with preflight validation, bounded downstream timeouts, explicit partial-failure traces and idempotent recovery across Projects 41, 42, 48, 49 and 50 | [Project 51 workflow and resilience evidence](project_51_end_to_end_workflow/README.md) |
| Public-health data science | Synthetic aggregate data generation, ETL, quality validation, SQLite, regional analytics and time-aware forecast baseline | [Project 38 analytics lab](project-38-public-health-analytics/README.md) |
| AI/ML engineering portfolio | 34 projects and 35 runnable demos across RAG, agent engineering, fine-tuning, MLOps, inference, safety and production integrations | [BARI AI/ML/Agentic Portfolio v2.2.0](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0) |
| Project 44 multilingual frontline assistant | English, Amharic and Afaan Oromoo offline retrieval, source attribution, abstention, privacy and emergency escalation guardrails, integrity-checked content pack | [Project 44 implementation](project_44_multilingual_assistant/README.md) · [Content review register](project_44_multilingual_assistant/CONTENT_REVIEW.md) |
| Project 43 ML lifecycle | Synthetic operational-risk classification, temporal holdout, subgroup diagnostics, PSI drift monitoring, model artifact and human release gate | [Project 43 MLOps assurance](project_43_operational_mlops/README.md) · [Model card](project_43_operational_mlops/MODEL_CARD.md) |
| Vacancy traceability | Each role requirement mapped to projects, professional experience, proof artifacts and gaps | [Requirement traceability matrix](docs/ROLE_REQUIREMENTS_TRACEABILITY.md) |
| Target architecture | Integrated architecture for HEP Assist / Extension Essentials-style workflows in low-connectivity settings | [Portfolio architecture](docs/PORTFOLIO_ARCHITECTURE.md) |
| Project crosswalk | Exact mapping of existing AI/ML projects to digital-health capabilities | [Project crosswalk](docs/PROJECT_CROSSWALK.md) |
| Capability and skills index | AI, ML, data science, data engineering, NLP, backend, mobile, interoperability, cloud, DevSecOps, analytics and leadership mapped to evidence and gaps | [Capability & skills index](docs/CAPABILITY_AND_SKILLS_INDEX.md) |
| Professional evidence | Accurate separation of EPHI, Safaricom, BARI and other work experience from GitHub demonstrations | [Professional experience evidence](docs/PROFESSIONAL_EXPERIENCE_EVIDENCE.md) |
| Quality and delivery | Engineering quality gates, clinical-safety boundaries and evidence plan | [Evidence and validation standard](docs/EVIDENCE_AND_VALIDATION_STANDARD.md) |
| Product and programme leadership | Sample product charter, two-sprint plan, RACI, QA/UAT, release gates, ToT and partner/donor narrative outline | [Product delivery playbook](docs/PRODUCT_DELIVERY_PLAYBOOK.md) |
| Gap closure roadmap | Prioritized integrated demonstrations—only where current evidence is insufficient | [Implementation roadmap](docs/IMPLEMENTATION_ROADMAP.md) |

## Executive positioning

The portfolio is organized around the work the role requires: leading the lifecycle of AI-enabled frontline health applications; translating community-health workflows into maintainable software; coordinating engineering teams and partners; integrating with national health information systems; delivering quality in low-connectivity environments; and establishing responsible AI and data governance.

The strongest professional foundation is the user's reported digital-health work at the Ethiopian Public Health Institute (EPHI), including DHIS2, eCHIS-related systems, CommCare/ODK/REDCap, interoperability and coordination with public-sector health stakeholders. Technology leadership at Safaricom and AI/ML advisory work through BARI add enterprise architecture, delivery governance, team leadership and applied AI engineering context. See the [experience evidence register](docs/PROFESSIONAL_EXPERIENCE_EVIDENCE.md).

## What is implemented today

### Project 35 — Digital Health AI Assistant

This repository currently contains a runnable FastAPI reference implementation with API-key authentication, synthetic maternal/newborn/child-health and immunization content, optional Qdrant sparse-vector retrieval with deterministic local lexical fallback, source attribution, abstention, a narrow deterministic safety gate, a versioned evaluation benchmark, synthetic FHIR R4 Patient/Observation fixtures, DHIS2/eCHIS adapter status boundaries, Docker assets, Kubernetes starter manifests, tests and GitHub Actions CI.

**Known boundaries:** Qdrant retrieval uses deterministic token feature hashing rather than learned semantic embeddings; if Qdrant is unavailable or not configured, the service falls back to local lexical retrieval; the 10-case benchmark is hand-authored and synthetic, with no independent clinical review; the safety gate is a narrow deterministic pattern check, not a clinical safety classifier or comprehensive prompt-injection defense; DHIS2/eCHIS adapters are stubs; FHIR fixtures are synthetic demonstrations rather than full profile-conformance validation. This is not a medical device or clinical decision-support system and must not be used to diagnose, triage, prescribe or make patient-care decisions.

Project 36's Android unit/build tasks have passed in earlier runs, including debug APK assembly, but the hosted emulator/instrumentation stage has not completed reliably because the emulator failed to boot. **Project 36 is intentionally marked WAITING and is not presented as end-to-end complete.** Its Android-to-Project 42 live workflow remains unverified. See [this repository's GitHub Actions](https://github.com/DJM2050/digital-health-ai-portfolio/actions) for run-level evidence. Build success does not establish field readiness.

### Project 35 — AI evaluation and safety test pack

A frozen 10-case synthetic benchmark now measures retrieval Recall@k, Precision@k, MRR, Hit Rate@k, source-ID citation precision, category-level retrieval performance and abstention behavior. A paired comparison command and live-Qdrant CI job compare Qdrant sparse retrieval with the local lexical baseline on identical cases. A narrow deterministic gate abstains on explicit prescribing/dosage requests and patient-record exfiltration language. The benchmark is a software regression tool only; source-ID overlap is not semantic citation entailment, and the safety gate is not clinically validated. See [Project 35 evaluation protocol](docs/PROJECT35_AI_EVALUATION.md).

### Project 38 — Public-Health Data Engineering & Analytics Lab

An initial standard-library Python implementation generates deterministic synthetic programme indicators for fictional facilities, validates and rejects invalid/duplicate records, persists accepted data in SQLite, aggregates monthly regional series and evaluates a rolling three-month baseline against a six-month time-ordered holdout. It reports MAE, RMSE and WAPE by region and indicator. This is an aggregate-data analytics demonstration—not a validated forecasting model, real DHIS2 feed, clinical prediction system or production dashboard.

### Project 37 — Digital Health Interoperability Sandbox

An initial synthetic-data FastAPI sandbox provides lightweight structural checks for selected FHIR R4 Patient/Observation resources, a narrow HL7 v2 ADT/ORU parser, DHIS2 aggregate payload-shape validation and a locally defined simulated eCHIS contract. The checks are deliberately limited: they are not official FHIR profile validation, full HL7 mapping, authenticated DHIS2 exchange, or a real eCHIS integration. CI has been expanded to execute Project 37 tests.

## Existing AI/ML engineering assets

The companion [BARI AI/ML/Agentic Systems Portfolio](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0) contains 34 standalone engineering projects and 35 runnable demonstrations. Relevant clusters include:

- **RAG, NLP and knowledge systems:** Projects 19, 23 and 34.
- **Fine-tuning, model development and evaluation:** Projects 04, 20, 28, 30, 31 and 32.
- **MLOps, feature/data quality and model lifecycle:** Projects 21, 22, 29 and 32.
- **Inference, deployment and platform integration:** Projects 06, 24 and 33.
- **Privacy, security and responsible AI:** Projects 08, 25 and 26.
- **Agentic workflows, QA and engineering governance:** Projects 01–05, 07, 09, 18 and 27.

See the [project-by-project crosswalk](docs/PROJECT_CROSSWALK.md). Existing projects are reused as evidence; they are not relabeled as digital-health deployments.

## Professional experience is not GitHub demo evidence

The portfolio maintains two separate evidence streams:

- **Professional experience:** work actually performed at EPHI, Safaricom, BARI Technologies and other employers. Support with CV details, references and sanitized artifacts.
- **Portfolio demonstrations:** code written for this repository using synthetic data and simulated endpoints. These demonstrate engineering approach, not a prior Ministry of Health deployment or clinical outcome.

No patient-identifiable data, government credentials, employer source code or confidential operational information should be committed.

## Recommended review path

1. Start with the [requirement traceability matrix](docs/ROLE_REQUIREMENTS_TRACEABILITY.md).
2. Review the [architecture](docs/PORTFOLIO_ARCHITECTURE.md), [Project 35](./), [Project 36 Android demo](project-36-android/README.md), [Project 37 interoperability sandbox](project-37-interoperability/README.md) and [Project 38 analytics lab](project-38-public-health-analytics/README.md).
3. Inspect the [AI/ML project crosswalk](docs/PROJECT_CROSSWALK.md).
4. Review [professional experience evidence](docs/PROFESSIONAL_EXPERIENCE_EVIDENCE.md).
5. Check the [validation standard](docs/EVIDENCE_AND_VALIDATION_STANDARD.md) and [gap roadmap](docs/IMPLEMENTATION_ROADMAP.md).

## Role context

Target vacancy: **Senior Manager, Digital Health (Ethiopia), Last Mile Health**. The role centers on HEP Assist and Extension Essentials, AI/mobile application engineering, Agile/Scrum leadership, QA/UAT, eCHIS/DHIS2 interoperability, offline-first Android, FHIR/HL7, cloud/platform operations, government and partner coordination, Training of Trainers, and grant/strategic communication. Applications close **4 January 2027, 11:59 PM East Africa Time**.

This repository is an evidence portfolio to support that application—not a substitute for the employer's own technical, clinical, security or governance approval.


### Project 39 — AI Quality, Safety & Governance Control Plane

A deterministic synthetic-data assessment evaluates model retrieval quality, abstention behavior, data completeness, lineage coverage, open high/critical incidents, model/dataset versioning and accountable ownership. It emits a per-control JSON report and always requires human approval; a passing result is explicitly not deployment authorization. The implementation now has an evidence adapter that consumes Project 35 evaluation output and Project 38 ETL quality counts. Project 38 does not yet provide field-level completeness or record lineage; those controls are deliberately marked unavailable and fail conservatively. This is a synthetic evidence pipeline, not connected to production telemetry, clinical incident systems, model registries or identity providers. See [Project 39 README](project-39-ai-governance/README.md) and [governance design](docs/PROJECT39_AI_GOVERNANCE.md).


### Projects 40–42 — Integrated engineering evidence

- **[Project 40 — Engineering & Assurance Dashboard](project_40_dashboard/README.md):** local evidence viewer combining synthetic AI evaluation, public-health data-quality and forecast diagnostics, and governance decisions.
- **[Project 41 — Platform Integration Gateway](project_41_platform/README.md):** role-protected API façade for lightweight FHIR/HL7/DHIS2 checks, a simulated eCHIS contract, request correlation, bounded audit metadata and Prometheus-style metrics.
- **[Project 42 — Offline Sync Ingestion Service](project_42_sync_service/README.md):** durable SQLite-backed sync API with idempotent replay, optimistic version checks, explicit HTTP 409 conflict handling and payload-free audit metadata. Designed as a server-side contract for Project 36's Android outbox.

The current `main` CI run completed successfully and executed the repository test suite plus synthetic evidence-generation steps for Projects 35 and 38–51, including Project 42 and the Project 51 cross-service workflow. This validates the automated checks in that run only; it does not establish clinical validation, production integration or field readiness. All three are synthetic portfolio demonstrations, not production health integrations.


### Project 45 — Operations observability and incident assurance

[Project 45](project_45_observability/README.md) adds a synthetic-data FastAPI service for per-service availability, HTTP 5xx rate, latency percentiles, SLO checks, explainable latency-tail signals and incident triage. It rejects patient/request-payload fields, generates a reproducible JSON evidence report and never authorizes automated remediation. The anomaly logic is deterministic—not an AI root-cause model—and the implementation is not connected to live OpenTelemetry, Prometheus, paging or production services.


### Project 46 — Digital Health Platform Operations Control Plane

[Project 46](project_46_control_plane/README.md) integrates Project 45 service assessments with an SQLite-backed incident lifecycle, alert deduplication, idempotent telemetry intake, operator audit history, Prometheus-format metrics and a local dashboard. It enforces open → acknowledged → resolved transitions and optimistic concurrency. Synthetic-only; no live gateway/sync telemetry, production identity/RBAC or automated remediation.


| Project 47 incident intelligence | Evidence-grounded incident summaries, signal-linked investigation hypotheses, service-level grouping and human-reviewed recommendations | [Project 47 implementation](project_47_incident_intelligence/README.md) |

### Project 47 — Evidence-Grounded Incident Intelligence

Project 47 analyzes structured Project 46-style incident records, links hypotheses to observed signals, distinguishes observations from unconfirmed causes and provides human-review recommendations. It is a deterministic synthetic-data reference service, not an autonomous AIOps or validated root-cause platform. It does not yet consume live Project 45/46 APIs, and it never authorizes automated remediation.


### Project 48 — Integrated Observability-to-Incident Intelligence

Connects Project 45 telemetry assessment to Project 46's actual in-process FastAPI ingestion and incident APIs, then sends persisted incident evidence to Project 47 for traceable human-reviewed analysis. Includes idempotent replay tests, strict schema validation and synthetic integration evidence. This remains an in-process synthetic demonstration, not a production integration.


## Project 49 — Programme Performance and Regional Variation Analytics

Project 49 extends Project 38's synthetic aggregate data into an indicator scorecard, target-attainment bands, descriptive trend, facility and regional summaries, reporting completeness/delay metrics and regional variation review questions. CI validates the API, duplicate/invalid row rejection and reproducible scorecard generation. Regional variation is descriptive only; no causal, equity, funding-allocation or clinical conclusions are supported. No official DHIS2/eCHIS feed or patient data is used.


### Project 50 — Executive Digital Health Programme Intelligence

Project 50 consolidates available AI evaluation, data quality, forecasting, governance, operational ML, service operations, incident and programme scorecard evidence into an executive review pack. It distinguishes missing evidence from positive evidence and retains human decision boundaries. All inputs in this portfolio workflow are synthetic or explicitly supplied demonstration evidence.

### Project 51 — End-to-End Workflow, Resilience and Recovery

Project 51 exercises the Project 41/42/48/49 service boundaries and Project 50 evidence consolidation through a single correlated workflow. It validates FHIR and sensitive-field constraints before durable sync, applies bounded downstream timeouts, reports explicit partial failures, and recovers through stable idempotency keys. Its payload-free SQLite execution ledger persists run/attempt history across app reconstruction, binds run IDs to request fingerprints, and exposes authenticated run inspection. A per-run SHA-256 event chain and append-only triggers detect event alteration; CI tests valid chains, blocked updates, and out-of-band tampering. Latest verified commit: `2f9e628b4b3d59c99c6ee5378d3f476aa1d09ba2`. Full repository CI passed **135 tests**, including **20 Project 51 tests**; Docker build, containerized workflow, authenticated ledger lookup and hash-chain integrity check passed. [Current repository Actions and run history](https://github.com/DJM2050/digital-health-ai-portfolio/actions).

The workflow uses in-process ASGI service boundaries and synthetic data. It is not a distributed production deployment, does not provide distributed transactions or automatic retries, and is not connected to live DHIS2/eCHIS or clinical systems.
#   d i g i t a l - h e a l t h - a i - p o r t f o l i o  
 