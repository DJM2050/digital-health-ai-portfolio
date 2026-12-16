# Existing AI/ML Portfolio — Digital Health Crosswalk

**Companion repository:** [BARI AI/ML/Agentic Systems Portfolio v2.2.0](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0)

The companion portfolio contains 34 standalone projects and 35 runnable demonstrations. These are transferable engineering assets, not evidence of health-sector deployment.

## Project-to-capability map

| # | Project | Vacancy relevance | Accurate presentation |
|---|---|---|---|
| 01 | AI-Native Quality Harness | QA, acceptance criteria, regression | General engineering quality demo |
| 02 | Agentic Code Review Sentinel | Code review, security, maintainability | Automated review aid; not a human-review substitute |
| 03 | Self-Healing API Reliability Agent | Reliability, retry and escalation | Reference reliability workflow |
| 04 | Agent Evaluation & Regression Lab | Model evaluation, QA/UAT and release gates | Reuse for health-domain evaluation sets |
| 05 | Repository Context Memory | Technical documentation and decision continuity | Engineering knowledge-management demo |
| 06 | AI FinOps Model Router | AI cost/quality/latency management | Cost-aware routing pattern |
| 07 | Human-Agent Engineering Control Plane | Delegation and controlled automation | Agent workflow orchestration |
| 08 | Secure Tool Gateway | Security, sandboxing and approval | AI tool security pattern |
| 09 | AI Incident Investigation Copilot | Incident analysis and evidence | Engineering incident investigation |
| 10 | Legacy Refactoring Factory | Legacy modernization | General modernization workflow |
| 11 | BARI Agentic Enterprise OS | Autonomy governance and authority | BARI reference architecture, not health deployment |
| 12 | Process Mining & Value-Stream Intelligence | HEW workflow and process analysis | Apply to synthetic event data |
| 13 | Digital Workforce & AgentOps Control Tower | Team capacity and authority governance | Enterprise workforce concept |
| 14 | Data/AI Product Marketplace | API/data/model product governance | Enterprise governance demo |
| 15 | Sovereign Deployment Factory | Government/on-prem hosting patterns | Deployment pattern, not MoH deployment |
| 16 | AI-Native Financial Operations OS | Budget controls and approvals | Not proof of donor funding |
| 17 | AI-Native Virtual Office OS | Collaboration and handoffs | General workflow orchestration |
| 18 | AI Agent Harness Engineering Lab | Task contracts, graders and budgets | Strong QA and delivery evidence |
| 19 | Advanced Hybrid RAG + GraphRAG Lab | Grounded knowledge retrieval, citations, abstention | AI retrieval engineering; no clinical validation |
| 20 | PEFT / LoRA Fine-Tuning Workbench | Fine-tuning and model adaptation | Workbench, not a clinically approved model |
| 21 | ML Feature Drift Monitor | Data/model drift monitoring | Reuse for synthetic public-health indicators |
| 22 | MLOps Experiment Tracker & Model Registry | Model lineage, versions and promotion | MLOps engineering evidence |
| 23 | Multimodal Document Intelligence & RAG | Guideline/document intelligence | Use only approved non-confidential source documents |
| 24 | LLM Inference Optimizer & Serving Router | Scalable AI serving and resource constraints | Inference optimization demo |
| 25 | Synthetic Data & Privacy Engineering Lab | Health data privacy and test-data governance | Particularly relevant synthetic-data evidence |
| 26 | AI Red-Team & Prompt-Injection Benchmark | Responsible AI and adversarial testing | Adapt to health-content safety boundaries |
| 27 | Long-Horizon Agent Orchestrator | Multi-step workflow orchestration | No autonomous care decisions |
| 28 | AI Research Scientist & Reproducibility Lab | Research rigor and reproducibility | General research workflow |
| 29 | Time-Series ML Lab | Public-health trend and anomaly analytics | Synthetic aggregate data only |
| 30 | Model Distillation & SLM Routing Lab | Compact models and low-resource inference | Candidate edge pattern; device feasibility must be measured |
| 31 | Preference Learning & Reward Optimization Lab | Preference optimization | Research demo, not clinical outcome optimization |
| 32 | Autonomous ML Engineer Experiment Lab | Cross-validation and experiment selection | Reproducible ML workflow |
| 33 | Production AI Platform Integration Stack | APIs, model serving, retrieval, tracking and telemetry | Platform engineering evidence; state actual deployment environment |
| 34 | Production RAG Service | Grounded query service, pluggable stores, model gateway, citations and tracing | Strong general RAG reference; not a live health service |

## Digital-health repository demonstrations (Projects 35–39)

| Project | Capability | Current evidence | Boundary |
|---|---|---|---|
| 35 | Digital-health AI assistant and evaluation | FastAPI service, optional Qdrant sparse-vector retrieval with deterministic lexical fallback, synthetic FHIR fixtures, abstention, 10-case benchmark, Recall@k/Precision@k/MRR/Hit Rate@k, citation-ID precision and category-level retrieval/abstention metrics | Not a validated clinical LLM or learned embedding retriever; sparse feature hashing is a retrieval baseline. Qdrant fallback is explicit; interoperability adapters remain stubs. |
| 36 | Offline-first Android workflow | Kotlin, Room, encrypted payloads, durable outbox, WorkManager, idempotency and conflict state; paired with Project 42 sync endpoint | Android JVM tests, debug APK assembly, verification and artifact upload pass. The first Android 35 emulator attempt timed out before device boot; an Android 34 / 4 GB retry is queued. Emulator/device persistence and live Android-to-API integration remain unverified. No field validation or production identity lifecycle. |
| 37 | Interoperability sandbox | Lightweight FHIR checks, narrow HL7 v2 parser, DHIS2 payload checks, simulated eCHIS contract, and exact-match four-entry local-code-to-LOINC crosswalk exposed by API | Not official profile conformance or live MoH/eCHIS integration. |
| 38 | Public-health data engineering | Synthetic ETL, validation, SQLite, regional aggregation and time-aware baseline evaluation | Aggregate synthetic data; no production feed or validated forecast. |
| 39 | AI quality and governance control plane | Combines Project 35 evaluation and Project 38 quality counts into release-control assessment; fails closed on unavailable lineage/completeness evidence | Synthetic evidence only; not clinical/regulatory approval. Human approval remains mandatory. |
| 40 | Digital health engineering and assurance dashboard | Consolidates synthetic AI, analytics and governance outputs into a local review dashboard | Static/local evidence viewer; no live telemetry or production health data. |
| 41 | Digital health platform integration gateway | Role-protected FastAPI façade, request correlation, lightweight FHIR/HL7/DHIS2 checks, simulated eCHIS contract and operational metrics | Demo token auth and in-memory audit; not production identity, official conformance or live system integration. |
| 42 | Offline sync ingestion service | Durable SQLite records, idempotent replay, optimistic concurrency, explicit conflict responses and payload-free audit metadata; server contract for Project 36 | Synthetic-only single-service reference; no OIDC, managed database, production scale, clinical workflow validation or field deployment. |

## Priority reuse

**Tier 1 — direct technical relevance:** 19, 34, 04, 18, 20, 30, 32, 21, 22, 29, 25, 26, 08, 33, 24.

**Tier 2 — leadership and operating model:** 01, 02, 07, 09, 12, 13, 14, 15.

**Tier 3 — supporting breadth:** 23, 28, 31, 03, 05, 10, 27.

## Integration strategy

Project 35 is the digital-health reference application. The companion projects supply reusable engineering patterns:
- Project 35 references 19/34 for retrieval, 04/18 for evaluation, 25/26 for privacy/safety, 33 for platform integration and 21/22 for monitoring/model lifecycle. Its CI now reports hit-rate@k and category-level retrieval/abstention metrics alongside the original aggregate measures. Qdrant sparse retrieval is optional; deterministic local lexical fallback remains available when Qdrant is not configured or unavailable.
- An offline-first Android demonstration should consume the same synthetic workflow contracts.
- Project 37 provides lightweight FHIR structural checks, a narrow HL7 v2 parser, DHIS2 payload-shape validation, a simulated eCHIS contract and an exact-match four-entry demonstration LOINC crosswalk. Official conformance, national terminology governance and live exchange remain gaps.
- Project 38 reuses 21/29/32 patterns for reproducible analytics and time-series evaluation. Project 39 consolidates Project 35 and 38 evidence into explicit governance controls. Project 40 makes the evidence reviewable; Project 41 provides the integration façade; Project 42 supplies the durable sync endpoint and conflict semantics for Project 36.
- Do not copy all 34 projects into this repository. Link to their exact directories in the companion repository.

## Link convention

Project directory URLs follow:

`https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0/tree/main/projects/NN-project-slug`

The companion README contains the authoritative project numbers, names and slugs. Verify the exact path before using deep links in an application.

## Evidence boundary

The companion portfolio describes itself as QA-gated with standalone source, tests and documentation. This is strong engineering evidence. It does not establish use in a health facility, MoH integration, clinical validation, production deployment or patient outcomes.


## Digital-health repository demonstrations (Projects 40–43)

| Project | Capability | Current evidence | Boundary |
|---|---|---|---|
| 40 | Engineering and assurance dashboard | Consolidated synthetic AI evaluation, analytics, forecast and governance evidence | Local evidence viewer; not production telemetry |
| 41 | Platform integration gateway | RBAC-protected validation façade, correlation IDs, bounded audit events and metrics | Simulated interoperability contracts; not national platform integration |
| 42 | Offline sync ingestion service | Durable SQLite ingestion, idempotency, version checks and explicit conflict responses | Synthetic-only service; no production identity or deployment |
| 43 | Public-health operational ML and MLOps assurance | Logistic regression, chronological holdout, classification metrics, subgroup diagnostics, PSI drift, model artifact and human release gate | Synthetic facility logistics target; not clinical or patient-level prediction; no operational approval |


## Project 44 — Multilingual frontline assistant

| Project | Capability | Current evidence | Boundary |
|---|---|---|---|
| 44 | Multilingual NLP and offline health-information access | English, Amharic and Afaan Oromoo language-explicit lexical retrieval; content-source attribution; abstention; privacy/emergency routing; SHA-256 integrity-checked offline content pack; 12-case benchmark | Draft translations require qualified review. No speech pipeline, clinical validation, Android integration or field deployment. |


## Project 45 — Operations observability and incident assurance

| Project | Capability | Current evidence | Boundary |
|---|---|---|---|
| 45 | Digital-health operations observability and incident triage | Synthetic API/sync service telemetry, availability and error-rate SLIs, p50/p95 latency, configurable SLO checks, deterministic latency-tail signal, incident candidates and human-review gate | No live OpenTelemetry/Prometheus ingestion, AI root-cause model, paging, durable incident store, rolling SLO history or production deployment. |


## Project 46 — Platform operations control plane

| Project | Capability | Current evidence | Boundary |
|---|---|---|---|
| 46 | Integrated incident operations | Project 45 SLI/SLO assessment adapter, telemetry batch idempotency, alert deduplication, SQLite incident lifecycle, audit, optimistic concurrency, operator dashboard and Prometheus-format metrics | No live gateway/sync ingestion, production identity/RBAC, paging, distributed storage, validated AI incident diagnosis or automated remediation. |


## Project 47 — Evidence-Grounded Incident Intelligence

| Project | Capability | Current evidence | Boundary |
|---|---|---|---|
| 47 | Incident intelligence and operational investigation support | Deterministic signal-to-hypothesis mapping, evidence references, service grouping, FastAPI endpoint, defensive validation and synthetic CI report | Structured synthetic records only; no live Project 45/46 connector, causal inference, LLM, paging, production telemetry or automated remediation. Hypotheses remain unconfirmed. |


## Project 48 — Integrated Incident Pipeline

| Project | Capability | Evidence | Boundary |
|---|---|---|---|
| 48 | End-to-end integration across observability, incident control plane and incident intelligence | Project 45 assessment; Project 46 ASGI API ingestion, idempotency and persistence; Project 47 evidence-linked analysis; API contract and replay tests; CI evidence report | In-process synthetic integration only; no live telemetry, public endpoint, production authentication, causal inference, clinical decision support or automated remediation. |


## Project 49 — Programme Performance and Regional Variation Analytics

Project 49 extends Project 38's synthetic aggregate data into an indicator scorecard, target-attainment bands, descriptive trend, facility and regional summaries, reporting completeness/delay metrics and regional variation review questions. CI validates the API, duplicate/invalid row rejection and reproducible scorecard generation. Regional variation is descriptive only; no causal, equity, funding-allocation or clinical conclusions are supported. No official DHIS2/eCHIS feed or patient data is used.


## Project 50 — Executive Digital Health Programme Intelligence

Project 50 consolidates Projects 35, 38, 39, 43, 46, 48 and 49 into a single synthetic executive evidence pack. It reports AI quality, data quality, forecast diagnostics, governance holds, operational ML status, service incidents and programme scorecard summaries with a source register. Missing inputs are marked missing and force an incomplete status; automated release, remediation, clinical use and funding allocation remain disabled. See [Project 50 design](PROJECT50_EXECUTIVE_INTELLIGENCE.md) and [implementation](../project_50_executive_intelligence/README.md). This is a portfolio integration, not a live programme information system.


## Project 51 — End-to-End Platform Workflow

Project 51 composes the actual FastAPI boundaries of Project 42 sync ingestion, Project 41 FHIR gateway validation, Project 48 observability-to-incident intelligence (Projects 45–47), Project 49 programme scorecard and Project 50 executive evidence consolidation. It uses in-process ASGI HTTP transports, synthetic fixtures, explicit step traces, idempotent sync requests and fail-closed input validation. Identifying patient fields are rejected. No public endpoint or live health-system connection is required. See [Project 51](../project_51_end_to_end_workflow/README.md). This is synthetic integration evidence, not a deployed health programme system.
