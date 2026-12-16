# Capability, Skills & Evidence Index

This index makes the portfolio searchable by capability rather than presenting an unstructured list of technologies. It maps skills to **professional evidence (P)**, **portfolio demonstrations (D)** and **remaining proof requirements (G)**.

## Evidence rules

- **P — Professional experience:** reported work performed in an organization. Validate with employment records, references and sanitized work examples.
- **D — Demonstration:** code, tests or documentation in the public portfolio. Demonstrations use synthetic or reference data unless explicitly stated otherwise.
- **G — Gap:** evidence is incomplete, simulated, unvalidated or not yet implemented.
- A technology appearing in a project does not, by itself, prove production deployment or professional mastery.

## Capability map

| Capability domain | Skills / technologies | Demonstration evidence | Professional evidence | Current proof boundary / next step |
|---|---|---|---|---|
| AI application engineering | LLM application patterns, prompt design, tool use, agent orchestration, grounded answers, citations, abstention | Companion portfolio Projects 07, 11, 18, 19, 27, 34; Project 35 FastAPI assistant | BARI advisory/R&D, subject to project-specific evidence | Project 35 uses lexical retrieval; no clinically approved LLM or autonomous care workflow. Add health-domain evaluation and model gateway. |
| Machine learning | Supervised learning, model selection, fine-tuning, PEFT/LoRA, distillation, small-language-model routing | Projects 20, 24, 28, 30, 31, 32 | BARI AI/ML R&D, subject to individual project evidence | Build a reproducible health/public-health experiment with baseline, leakage controls, model card and error analysis. |
| Data science and statistical analysis | Python, SQL, exploratory analysis, time-series, forecasting, classification, subgroup diagnostics, model evaluation, reproducibility | Project 38 synthetic ETL, regional aggregation and forecast baseline; Project 43 temporal-holdout classification and subgroup/drift diagnostics; Project 49 programme scorecards; companion Projects 28, 29, 32 | EPHI health information/data workflows; Safaricom operational analytics where supported by work artifacts | Implemented synthetic demonstrations, not real programme analytics or validated clinical prediction. Next: richer statistical analysis, independent review, documented assumptions and Power BI-compatible interactive reporting. |
| Data engineering and quality | Data ingestion, validation, transformation, schema contracts, data quality, lineage, metadata, reconciliation | Project 38 synthetic ETL, validation and SQLite persistence; Project 39 governance evidence adapter; Project 49 scorecard quality checks; Projects 21, 22, 25, 29 and 37 | EPHI national data-management and health information systems responsibilities | Synthetic ETL and quality checks are implemented. Field-level lineage, authorized live exchange, richer reconciliation and production data governance remain gaps. |
| NLP and information retrieval | Text processing, document intelligence, hybrid retrieval, GraphRAG patterns, semantic search concepts, evaluation | Projects 19, 23, 34; Project 35 lexical retrieval baseline | BARI AI R&D; no specific production clinical NLP claim | Add multilingual corpus governance and expert-reviewed evaluation. Do not claim Amharic/Afaan Oromoo voice or NLP delivery without direct evidence. |
| AI quality governance and release assurance | Evidence adapters, model-quality thresholds, abstention checks, data-quality/lineage gates, incident blockers, versioning, accountable ownership, human approval | Project 39 consumes Project 35 evaluation and Project 38 ETL evidence; integrated CI produces machine-readable assessment | Safaricom technology strategy and governance leadership | Synthetic-only. Missing lineage/completeness evidence is conservatively failed. Add signed provenance, RBAC, immutable audit, expert-approved thresholds and production connectors. |\n| Responsible AI and AI security | Privacy engineering, synthetic data, prompt-injection testing, secure tool access, human oversight, model-risk controls | Projects 08, 25, 26; Project 35 abstention and synthetic-only boundary | Safaricom technology governance/security leadership; BARI AI governance work where evidenced | Add healthcare DPIA, threat model, clinical hazard analysis, audit controls and independent review. |
| MLOps and model lifecycle | Experiment tracking, model registry, drift monitoring, inference optimization, deployment patterns, observability | Projects 21, 22, 24, 32, 33 | Safaricom technology operations/governance; BARI engineering initiatives | Add reproducible build, model promotion/rollback, monitoring dashboard and tested deployment pipeline. |
| Backend and API engineering | Python, FastAPI, REST, Pydantic, authentication boundary, API contracts, service design | Project 35; Project 37 FastAPI endpoints; Projects 33–34 | EPHI and Safaricom systems/architecture experience | Add OpenAPI contract tests, authorization matrix, rate limiting, audit events and load tests. |
| Mobile and offline-first engineering | Kotlin, Android, Room, WorkManager, encrypted payloads, durable outbox, idempotency, conflict states | Project 36 Android reference app paired with Project 42 durable sync API; Android JVM tests and debug APK build pass | EPHI field health-information systems context | Emulator/device persistence and live API integration remain unverified; token expiry/refresh, conflict-resolution UX, field testing and production release remain gaps. |
| Digital health interoperability | FHIR R4 resource concepts, HL7 v2 message structure, DHIS2 payload patterns, eCHIS contract concepts, API mediation | Project 37 lightweight checks and narrow parser; Project 35 synthetic FHIR fixtures | EPHI DHIS2, eCHIS-related systems, CommCare, ODK, REDCap and HL7/FHIR exposure | No official profile validation, full mapping, live DHIS2 exchange, authorized eCHIS integration or deployed OpenHIM gateway. |
| Databases and persistence | Relational data concepts, local persistence, schema evolution, data integrity, transaction/outbox patterns | Project 36 Room persistence; Projects 21–22 and 33 | EPHI information systems and Safaricom enterprise systems | Add migration tests, backup/restore, server-side persistence, retention and access-control design. |
| Cloud, containers and platform engineering | Docker, Docker Compose, Kubernetes manifests, service configuration, deployment architecture | Project 35 Docker/Compose and Kubernetes starter; companion Projects 15, 24, 33 | Safaricom enterprise architecture, cloud/platform and operations scope where supported | Starter assets are not proof of a production cloud deployment. Add IaC implementation evidence only where personally performed; otherwise label as familiarity. |
| DevSecOps and quality engineering | GitHub Actions, pytest, Android Gradle tests/build, dependency management, secure release gates, test automation | Project 35 Python CI; Project 36 Android CI; Project 37 tests; Projects 01, 04, 18 | Safaricom technology operations and governance | Current CI is green for the recorded branch runs. Add security scanning, coverage, API integration, device, performance and release evidence. |
| Analytics and executive reporting | SQL, KPI design, regional scorecards, operational dashboards, governance reporting, executive decision support | Projects 38, 40, 49 and 50: synthetic analytics, engineering assurance dashboard, programme performance scorecard and executive evidence pack | Safaricom governance dashboards and operational reporting; EPHI health information reporting | Interactive Power BI implementation, approved indicator definitions, live data lineage and user acceptance remain gaps; current outputs are synthetic/local evidence. |
| Enterprise architecture and governance | Solution architecture, standards, risk, controls, portfolio governance, operating models, decision records | Portfolio architecture, security and delivery documents; Projects 11, 14, 15 | Safaricom strategy/governance and solution architecture; EPHI systems leadership | Prepare sanitized architecture decision records and outcome-based case studies. |
| Engineering leadership and delivery | Matrix leadership, team coordination, prioritization, Agile/Scrum, mentoring, vendor/partner coordination, QA/UAT | Product Delivery Playbook, proposed sprint plan, Projects 01, 02, 07, 18 | Safaricom regional/matrix technology leadership; EPHI team leadership and coordination | Planning documents are examples, not proof of Scrum Master appointment or completed sprints. Add specific, verifiable delivery case studies and clarify direct vs matrix team size. |
| Public-sector and partner engagement | Government coordination, stakeholder management, service delivery context, capacity building, Training of Trainers | Product Delivery Playbook and interoperability architecture | EPHI coordination with MoH, NDRMC and regional health bureaus; training experience | Add sanitized stakeholder examples, ToT materials and measurable training outcomes. |
| Programme, donor and executive communication | Product strategy, concept-note structure, technical narrative, budget/risk assumptions, executive briefs | Sample outline in Product Delivery Playbook | Safaricom executive governance communication; grant-writing/funding outcomes not established | Do not claim grants won, funds secured or donor reports authored without evidence. Produce a clearly labeled sample technical annex. |

## Technical stack visibility

The portfolio should make the following technologies discoverable in the relevant project READMEs and evidence, without implying equal depth in every tool:

- **Languages:** Python, SQL, Kotlin; JavaScript/TypeScript only where a project actually uses them.
- **AI/ML:** LLM application patterns, NLP, RAG, agent workflows, PEFT/LoRA, distillation, time-series ML, evaluation, inference and MLOps.
- **Data:** data modelling, ETL, data quality, synthetic data, analytics, forecasting and reporting.
- **Digital health:** FHIR R4 concepts, HL7 v2, DHIS2, eCHIS contract simulation, API interoperability.
- **Backend/mobile:** FastAPI, REST, Pydantic, Android, Room, WorkManager and device Keystore.
- **Platform/DevOps:** Docker, Compose, Kubernetes starter manifests, GitHub Actions, pytest and Gradle.
- **Governance/security:** privacy engineering, secure API boundaries, threat modelling, auditability, responsible AI and release controls.
- **Leadership:** architecture governance, portfolio prioritization, matrix delivery, mentoring, stakeholder coordination, QA/UAT and operational reporting.

## Professional evidence register

| Organization / role context | Evidence to foreground | Keep distinct from |
|---|---|---|
| EPHI — National Data Management & Information Systems | DHIS2, eCHIS-related workflows, CommCare/ODK/REDCap, interoperability exposure, health data systems, public-sector coordination and training | Project 35/37 are independent synthetic demonstrations, not EPHI systems. |
| Safaricom — technology strategy, governance, architecture and regional leadership | Enterprise architecture, governance, operational delivery, cross-functional coordination, dashboards and team leadership | Telecom delivery is transferable leadership evidence, not digital-health deployment. |
| BARI Technologies — CTAIO advisory / part-time | AI/ML strategy, computer vision, image-data mining and independent AI engineering R&D | Do not present all companion portfolio work as commercial customer deployments. |
| Companion GitHub portfolio | 34 AI/ML engineering projects and 35 runnable demonstrations, as described by its portfolio index | Project count is not a substitute for project-specific quality, execution evidence or production outcomes. |

## Priority evidence closure

1. **Data science:** create a synthetic public-health ETL and analytics project with data dictionary, quality checks, SQL/Python analysis, baseline forecasting, subgroup/error analysis and a Power BI-compatible output.
2. **Health AI evaluation:** create a curated synthetic evaluation set with expert-review placeholders, citation correctness, abstention, safety and multilingual test dimensions.
3. **Interoperability:** strengthen Project 37 with official FHIR validation tooling, richer HL7 tests, terminology mapping and reconciliation; keep live connections gated by authorization.
4. **Mobile reliability:** implement a local mock sync server and integration tests for duplicate delivery, retry, conflict review, authentication expiry and process restart.
5. **Leadership proof:** attach sanitized, outcome-based case studies and artifacts for team leadership, architecture decisions, delivery governance, training and partner coordination.

## Reviewer interpretation

The strongest current positioning is the combination of EPHI digital-health ecosystem experience, Safaricom senior technology leadership, BARI AI/ML advisory/R&D and a growing set of runnable synthetic engineering demonstrations. The largest remaining technical gaps are health-specific data science, validated interoperability, production-grade offline synchronization and health-domain AI evaluation. These should be closed with evidence—not hidden behind broad technology lists.
