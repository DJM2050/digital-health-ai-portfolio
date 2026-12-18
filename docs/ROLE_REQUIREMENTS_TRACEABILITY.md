# Senior Manager, Digital Health — Requirement Traceability Matrix

**Target:** Last Mile Health, Senior Manager, Digital Health (Ethiopia). This matrix covers the Senior Manager role only; the Coordinator role is out of scope.

## Evidence labels
- **P — Professional experience:** work reported as performed in an organization; validate with CV, references and sanitized evidence.
- **D — Demonstration:** executable or documented portfolio work using synthetic/reference data.
- **G — Gap:** not yet evidenced sufficiently; requires implementation, validation or a truthful experience statement.

## Requirement matrix

| Vacancy requirement | Existing AI/digital-health evidence | Professional experience evidence | Remaining evidence / status |
|---|---|---|---|
| End-to-end design, architecture, engineering and testing of HEP Assist / Extension Essentials-type products | D: Project 35 FastAPI reference assistant; companion Projects 18, 33, 34 | P: EPHI national data-management/information-systems leadership; Safaricom technology strategy and architecture leadership | G: product requirements, ADRs, delivery plan, acceptance suite. Do not claim to have built LMH products. |
| AI applications, LLMs, NLP and grounded knowledge assistance | D: Projects 19, 23, 34; Project 35 local lexical retrieval | P: BARI AI/ML advisory and R&D, subject to specific project proof | G: expert-reviewed health evaluation set, multilingual evaluation, approved model gateway. Project 35 is not a validated clinical LLM. |
| Fine-tune and deploy scalable AI | D: Project 20 PEFT/LoRA, 30 distillation/SLM, 24 inference, 33 platform | P: BARI AI/ML initiatives; distinguish prototype from deployment | G: reproducible health-domain fine-tuning experiment, data governance, model card, deployment/rollback evidence. |
| Multilingual frontline tools, NLP and low-connectivity access | D: Project 44 English/Amharic/Afaan Oromoo explicit-language retrieval, offline JSON content pack, source attribution, abstention and hand-authored three-language benchmark | P: EPHI digital-health and health-information systems experience; frontline workflow exposure must be evidenced accurately | **Partial D:** lexical reference assistant and tests. G: qualified translation/content approval, representative HEW usability testing, speech integration, offline Android integration, security and field validation. Not clinical decision support. |
| Clinical decision support | D: Project 35 is non-clinical grounded retrieval only | P: EPHI public-health information systems context; not proof of CDS engine development | G: clinical workflow specification, clinical governance, hazard analysis and expert evaluation. |
| Mobile/web systems for low-connectivity environments | D: Project 36 Kotlin Android demo: Room persistence, AES-GCM payload encryption, durable outbox, WorkManager sync, idempotency and explicit conflict state; Project 35 FastAPI service | P: EPHI field health-information systems experience | **D — implementation milestone closed; runtime acceptance deferred:** Android source, JVM tests and debug APK build are implemented. The emulator workflow includes Room persistence/outbox recovery plus WorkManager-to-Project 42 authenticated HTTP synchronization and an independent server-version receipt check, with bounded runtime limits. Emulator instrumentation is not yet verified; do not claim device-tested, end-to-end runtime pass or field readiness. G: stable emulator/device execution, live sync confirmation, identity/token lifecycle, conflict resolution, localization, accessibility, process-kill/replay/migration/performance tests and field usability validation. Not field-ready. |
| Agile/Scrum, sprint planning, backlog, QA/UAT | D: Projects 01, 04, 07, 18 | P: Safaricom technology delivery/governance and multi-team leadership; EPHI team coordination | G: sanitized backlog, sprint plan, definition of done, QA/UAT plan, defect triage and retrospective. |
| Scrum Master duties, Jira, standups, code reviews, delegation | D: Projects 02, 07, 18 | P: Safaricom leadership across regional/matrix teams; reported scope of about 45 staff | G: evidence of Jira use, formal Scrum Master duties, vendor coordination and code review. Include only if supportable. |
| eCHIS and DHIS2 interoperability | D: Project 37 validates DHIS2 payload shape and a simulated eCHIS contract; Project 35 adapter boundaries; Project 33 integration patterns | P: EPHI DHIS2, eCHIS-related systems, CommCare, ODK and REDCap; reported work across 100+ facilities and nine regions | **Partial D:** synthetic payload checks only. G: authorized DHIS2 sandbox exchange, official eCHIS contract, metadata/terminology mapping, authentication, reconciliation and data-governance approval. |
| FHIR/HL7, APIs and interoperability | D: Project 37 lightweight FHIR Patient/Observation shape checks and narrow HL7 v2 ADT/ORU parser; Project 35 synthetic FHIR fixtures; Project 33 | P: EPHI HL7/FHIR interoperability exposure | **Partial D:** structural checks and limited parsing only. G: official FHIR R4 profile validation, complete message mapping, terminology binding, versioned exchange contracts, negative tests and workflow documentation. |
| Public-health operational ML, model evaluation and monitoring | D: Project 43 synthetic facility logistics classifier with chronological holdout, ROC-AUC/average precision/Brier score, region/facility subgroup diagnostics, PSI drift report, model artifact and explicit human release gate | P: EPHI health-information/data workflows; Safaricom operational analytics and governance where supported by artifacts | **Partial D:** complete synthetic ML lifecycle runs in CI. G: real authorized data, prospective validation, operational calibration, independent programme review, model registry, production monitoring and accountable approval. Not a clinical or patient-risk model. |
| Public-health data science, analytics and reporting | D: Project 38 synthetic ETL, SQLite aggregation, time-aware moving-average evaluation and regional error metrics; companion Projects 28, 29, 32 | P: EPHI health information/data workflows; Safaricom operational dashboards and reporting where supported by work artifacts | **Partial D:** reproducible aggregate-data baseline implemented. G: richer SQL analysis, subgroup/fairness interpretation, model comparison, data dictionary and Power BI-compatible dashboard. |
| Database, architecture, cloud and backend services | D: Projects 22, 33, 34; Project 35 FastAPI/Docker/Kubernetes starter | P: Safaricom enterprise architecture/operations; EPHI information systems | G: schema/migration strategy, cloud deployment, backup/restore and load-test evidence. |
| OppiaMobile/Moodle and MOH on-premises infrastructure | D: Project 33 platform patterns; Project 15 sovereign deployment | P: enterprise infrastructure/data-center experience where supported by CV | G: OppiaMobile/Moodle administration and on-prem migration runbook. No direct OppiaMobile claim currently evidenced. |
| DevOps, CI/CD, end-to-end testing and releases | D: Projects 01, 04, 18, 22, 33; Project 35 GitHub Actions and pytest | P: Safaricom technology operations/governance and EPHI systems management | G: API, contract, integration, security, accessibility, mobile sync and performance tests. |
| AI quality governance, release risk and accountability | D: Project 39 consumes Project 35 AI evaluation and Project 38 data-quality outputs; applies model, abstention, incident, ownership and version controls; preserves human approval | P: Safaricom technology strategy/governance and security leadership | **Partial D:** synthetic integrated evidence pipeline and conservative hold behavior. G: production evidence connectors, signed provenance, RBAC, durable audit, expert-approved thresholds and formal clinical/security approvals. |
| Responsible AI, privacy and healthcare data governance | D: Projects 08, 25, 26; Project 35 synthetic-only and abstention boundaries | P: technology governance and security leadership | G: healthcare DPIA, threat model, clinical safety case, retention/authorization design, model card and independent review. |
| Translate HEW/clinical workflows into architecture | D: Project 35 public-health taxonomy is a starter only | P: EPHI health information systems and field implementation exposure | G: HEW journey maps, task analysis, user stories, usability protocol and domain-expert sign-off. |
| Government/MoH/NGO/donor coordination | D: architecture and interoperability documents demonstrate planning method only | P: EPHI coordination with MoH, NDRMC and regional health bureaus; Safaricom cross-functional governance | G: stakeholder map, decision log, governance cadence and donor/partner case study. |
| Training of Trainers and mentorship | D: documentation/training assets planned | P: EPHI DHIS2 customization/deployment/training; Wollega University technology training | G: ToT curriculum, facilitator guide, learner assessment, training evaluation and train-back evidence. |
| Grant proposals, donor reports and concept notes | D: technical architecture and evaluation annexes can support a sample proposal | P: not specifically evidenced in available experience context | G: sanitized writing samples or actual contributions. Do not claim grants won or funds secured without evidence. |
| Diplomatic negotiation and executive communication | D: executive architecture briefs and decision records | P: Safaricom technology strategy/governance and EPHI public-sector coordination | G: stakeholder case studies with situation, personal role, negotiation and outcome. |
| Local-language NLP/voice (advantage) | D: Projects 19, 23, 34 provide transferable retrieval patterns | P: delivered local-language NLP/voice systems not established here | G: licensed corpus, expert-reviewed test set, speech/text evaluation and language-specific metrics. |
| OppiaMobile or offline-first rural tools (advantage) | D: no direct OppiaMobile project yet | P: EPHI field systems experience is relevant but not equivalent to OppiaMobile development | G: OppiaMobile sandbox exercise and Android offline-first demonstration. |
| Grant-funded digital public infrastructure (advantage) | D: sample technical concept note only | P: funding success not established in available evidence | G: document actual role and award only if verifiable. |

## Local-language capability and validation

The portfolio owner is a native speaker of Amharic and Afaan Oromoo. This should be presented as a relevant language capability for local NLP, content review and frontline product design—not as a substitute for independent translation review, clinical approval or measured model performance. The new [Ethiopian Local-Language Health AI Validation Protocol](ETHIOPIAN_LOCAL_LANGUAGE_HEALTH_AI_VALIDATION_PROTOCOL.md) defines per-language datasets, code-switching and dialect coverage, evaluation metrics, human review and release gates.

## Coverage interpretation

The existing AI portfolio is strong in AI engineering, RAG, fine-tuning, MLOps, inference, security and platform integration. EPHI is the primary professional evidence for Ethiopia digital-health systems and public-sector health ecosystem work. Safaricom contributes senior technology leadership and governance; BARI contributes AI/ML advisory and R&D.

The highest-value gaps are:
1. Offline-first Android field application with resilient synchronization.
2. Tested FHIR/HL7 and DHIS2 interoperability sandbox, with eCHIS clearly simulated until authorized.
3. Public-health data engineering and data-science demonstration with reproducible evaluation and fairness analysis.
4. Health-specific AI safety and evaluation.
5. Product delivery artifacts: backlog, sprint plan, QA/UAT, release, incident and ToT packs.
6. Executive/government/donor-facing strategy and technical narrative artifacts.

## Claim discipline

A project link proves only what its code, tests and documentation demonstrate. It does not prove professional employment, production use, clinical validity, national platform integration, donor funding or patient outcomes. Those claims require separate professional evidence.


## Updated implementation evidence: Projects 40–42

| Vacancy capability | Portfolio evidence | What it demonstrates | Remaining validation boundary |
|---|---|---|---|
| Technical platform oversight and operational visibility | [Project 40](../project_40_dashboard/README.md) | A unified local view of AI evaluation, data-quality diagnostics, forecast metrics and governance control outcomes | Synthetic reports only; no live production telemetry, SLO history or service-management integration. |
| API architecture, interoperability and access control | [Project 41](../project_41_platform/README.md) | FastAPI service design, role-based authorization, request correlation, bounded audit metadata, metrics and lightweight FHIR/HL7/DHIS2 validation | Demo bearer tokens, in-memory audit, narrow validators and simulated eCHIS contract; no production identity provider or official conformance. |
| Offline-first mobile synchronization and backend integration | [Project 36](../project-36-android/README.md) + [Project 42](../project_42_sync_service/README.md) | Android Room/outbox/WorkManager pattern paired with server-side idempotency, replay protection, optimistic versioning and explicit conflict responses | Server-side Android-envelope acceptance, replay and authentication contract tests are implemented; Android now uses the matching endpoint and encrypted demo-token storage. Emulator/device network-transition tests, token expiry/refresh, process-death recovery, managed database and conflict-resolution UX remain outstanding. |
| Quality engineering and evidence-based delivery | Integrated [CI workflow](../.github/workflows/ci.yml) | Automated tests across Projects 35, 37–42 plus repeatable AI evaluation, synthetic analytics, governance assessment and dashboard artifact generation | CI passing does not establish clinical safety, security certification, production readiness or field outcomes. |

These additions strengthen the **portfolio demonstration** evidence only. They do not change the separate **professional experience** evidence: EPHI remains the basis for actual DHIS2, REDCap/eCHIS and health-information-system experience; Safaricom remains the basis for technology leadership and governance. Do not represent Projects 35–42 as deployed at EPHI, MoH, Last Mile Health or any health facility.


## Updated implementation evidence: Project 45

| Vacancy capability | Portfolio evidence | What it demonstrates | Remaining validation boundary |
|---|---|---|---|
| Reliability engineering, observability and incident management | [Project 45](../project_45_observability/README.md) | Synthetic per-service availability, 5xx rate, latency percentiles, SLO checks, explainable anomaly signals, incident triage, privacy-by-contract and human-controlled remediation | No live telemetry, OpenTelemetry exporter, production paging, durable incident system, rolling SLO history, validated anomaly model or production deployment. This is demonstration evidence only. |
| DevOps, test automation and operational assurance | [Integrated CI](../.github/workflows/ci.yml) | Project 45 tests and deterministic evidence generation are part of repository CI | CI success verifies configured tests and artifact generation only; it does not establish production reliability or clinical safety. |


## Updated implementation evidence: Project 46

| Vacancy capability | Portfolio evidence | What it demonstrates | Remaining validation boundary |
|---|---|---|---|
| Platform operations, incident management and service reliability | [Project 46](../project_46_control_plane/README.md) | Idempotent telemetry intake, alert deduplication, persisted incident lifecycle, optimistic concurrency, audit history, metrics and operator dashboard | Synthetic telemetry only; no live Project 41/42 integrations, production RBAC, paging, SLO burn-rate analytics or automated remediation. |
| Engineering quality and operational governance | Project 46 CI tests | Lifecycle, replay, concurrency, privacy boundary and SQLite persistence tests | CI is software test evidence, not production operational assurance. |


| Incident analysis, reliability investigation and operational decision support | D: Project 45 synthetic SLO/anomaly assessment; Project 46 incident lifecycle; Project 47 signal-linked hypotheses and human-review recommendations | P: Safaricom technology operations/governance leadership where supported by sanitized work evidence | G: live telemetry connectors, distributed trace/dependency context, validated incident outcomes, production on-call integration and operational effectiveness measurement. Project 47 is synthetic and deterministic; hypotheses are not confirmed root causes. |


| End-to-end integration architecture and operational incident lifecycle | D: Project 48 demonstrates telemetry assessment → API-based incident ingestion/persistence → evidence-linked incident intelligence, with idempotent replay and CI tests | P: Safaricom technology operations, architecture and governance leadership where supported by sanitized work evidence; EPHI interoperability background remains separate from this synthetic portfolio | G: live production integrations, secure identity/TLS, distributed deployment, real operational incident outcomes, on-call/SIEM integration and measured service improvements. Project 48 uses synthetic telemetry only. |


## Project 49 — Programme Performance and Regional Variation Analytics

Project 49 extends Project 38's synthetic aggregate data into an indicator scorecard, target-attainment bands, descriptive trend, facility and regional summaries, reporting completeness/delay metrics and regional variation review questions. CI validates the API, duplicate/invalid row rejection and reproducible scorecard generation. Regional variation is descriptive only; no causal, equity, funding-allocation or clinical conclusions are supported. No official DHIS2/eCHIS feed or patient data is used.


## Project 50 — Executive management integration evidence

D: Project 50 integrates synthetic evidence from AI evaluation, public-health data quality and forecast diagnostics, AI governance, operational ML, service operations, incident intelligence and programme scorecards. It generates an executive JSON report and local HTML evidence viewer with provenance, missing-evidence handling and human-review boundaries. P: Safaricom technology strategy/governance and EPHI health-information systems experience remain separate professional evidence. G: authorized live data connectors, official indicator definitions, production identity/audit controls, executive user acceptance, programme owner validation and operational deployment. Project 50 is not a live LMH/MoH platform and must not be represented as one.


## Project 51 — Cross-service end-to-end engineering evidence

D: Project 51 demonstrates a traced synthetic workflow across Project 41 FHIR validation, Project 42 offline sync ingestion, Project 48 observability/incident intelligence, Project 49 programme scorecard analytics and Project 50 executive evidence consolidation. Resilience evidence includes preflight-before-write validation, configurable downstream timeouts, injected-service outage tests, explicit failed/partial-failure traces, correlation propagation, stable idempotent recovery, and a payload-free SQLite execution ledger with authenticated run lookup, request-fingerprint binding, attempt history and app-restart persistence. On commit `2f9e628b4b3d59c99c6ee5378d3f476aa1d09ba2`, full repository CI passed 135 tests, including 20 Project 51 tests; Docker build, container HTTP execution, authenticated persisted-ledger lookup and SHA-256 event-chain integrity verification passed. Append-only controls and tamper detection are covered by deterministic tests. P: This is a synthetic portfolio demonstration, not production deployment or actual LMH/MoH integration. G: multi-instance distributed orchestration, automatic retry/backoff, circuit breaking, production identity/TLS, real data agreements, full standards conformance, field validation, operational support and programme owner acceptance.


## New role-aligned engineering series: Projects 01–34

The new series is a planned evidence programme; only Project 01 currently has a design-stage evidence pack. The catalogue records project-level acceptance evidence and delivery dependencies. Do not treat planned items as completed capabilities.

| Vacancy requirement / gap | New project mapping | Evidence target |
|---|---|---|
| Product discovery, HEP Assist / Extension Essentials-type product design | 01–02 | HEW workflow discovery, product charter, task state model, backlog and acceptance tests |
| Maternal/newborn, child health, immunization and referral workflows | 03–06 | Synthetic workflow state machines, referral acknowledgement and exception handling; clinical review required |
| Supervisor workflows and offline access | 07–09 | Role-scoped operations console, signed offline content, secure Android session lifecycle |
| Local-language content and accessibility | 10–11, 27–28 | Qualified translation workflow, speech benchmark and low-resource language model/speech experiments |
| Clinical content governance and safety | 12–13 | Source/version approval, hazard log, human escalation and explicit non-clinical boundaries |
| FHIR/HL7/DHIS2/eCHIS interoperability | 14–19 | Published-profile validation, mapping/reconciliation, simulated eCHIS contracts and terminology review |
| Data quality, engineering, analytics and ML | 20–24 | Lineage-aware ETL, temporal model comparison, indicator/cohort analytics and privacy-aware geographic analysis |
| Health AI/LLM/NLP and responsible AI | 25–29 | Governed model gateway, expert-reviewed evaluation protocol, permitted adaptation experiments and red-team tests |
| Privacy, security, DevSecOps and deployment | 30–32 | DPIA-style assessment, threat model, SBOM/security gates, deployment and restore evidence |
| QA/UAT, field simulation, training and adoption | 33–34 | Reproducible test harness, field-scenario simulations, ToT curriculum and learning-platform integration boundary |

The Projects 01–34 catalogue is at [PROJECTS_01_34_ROLE_ALIGNED_CATALOG.md](PROJECTS_01_34_ROLE_ALIGNED_CATALOG.md). Project 01's initial discovery pack is at [project_01_hew_product_discovery/README.md](../project_01_hew_product_discovery/README.md).


## Projects 24–34 — Additional role evidence

- **24 Geographic coverage:** synthetic nearest-facility distance, weighted coverage and population uncertainty; road-network, facility capacity and official equity validation remain gaps.
- **25 Governed model gateway:** allowlisted task routing, role/authentication checks, prompt fingerprinting and fail-closed local stub; no production provider integration or inference.
- **26 RAG evaluation:** retrieval recall, MRR, citation-ID precision and abstention tests; independent clinical/expert adjudication remains outstanding.
- **27 Low-resource adaptation:** corpus permission gate, content deduplication, deterministic holdout and optional local PEFT training entry point; no model training or language-quality gain claimed.
- **28 Speech pipeline:** provider-neutral ASR/TTS contract and WER/CER metrics; no configured speech engine or representative native-speaker evaluation.
- **29 AI red-team:** deterministic prompt injection, secret disclosure, tool-injection and clinical-overreach test cases; not a substitute for model-specific adversarial testing.
- **30 Privacy/threat modelling:** synthetic data-flow inventory and STRIDE assessment; legal basis, controller decisions, DPIA approval and residual risk acceptance require the actual organization.
- **31 DevSecOps:** CycloneDX dependency inventory and basic secret-pattern scan; full SAST, dependency CVE, container, IaC and signed provenance gates remain follow-on work.
- **32 Deployment/DR:** local SQLite backup/restore integrity and hash verification; no sovereign infrastructure, high availability or measured RPO/RTO claim.
- **33 QA/UAT:** deterministic field scenario contracts; physical device, field-worker, accessibility, language and partner UAT remain unperformed.
- **34 Training/ToT:** illustrative curriculum, assessment and Moodle/OppiaMobile-neutral event adapter; no real LMS connection or training delivery.

All 24–34 demonstrations use synthetic/local-only evidence. Automated tests establish only the tested code paths; they do not establish production readiness, clinical validation, legal compliance or partner acceptance.


**Automated validation:** Full repository tests, Projects 24–34 API checks and evidence benchmarks passed in [CI run 50054115863](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50054115863). Project 31's separate advisory Bandit/pip-audit workflow completed and uploaded reports in [security run 50054115772](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50054115772). These results validate the automated code paths only; they do not establish clinical, legal, institutional, production or field acceptance.


## Projects 52–64 — Applied Health AI/ML Engineering Extension

| Vacancy capability | Portfolio evidence added | Current evidence status and remaining gate |
|---|---|---|
| Clinical LLM selection/adaptation, LoRA/QLoRA and preference evaluation | [Project 52](../project_52_clinical_llm_finetune/README.md) | Design baseline only. No fine-tuning, DPO/RLHF or clinical reasoning validation claimed. Requires reproducible training, leakage-safe data, model card and qualified review. |
| Ethiopian-language ASR and TTS | [Projects 53–54](../project_53_ethiopian_asr_finetune/README.md) · [Project 54](../project_54_ethiopian_tts_finetune/README.md) | Design baselines only. No model training or representative corpus claimed. Requires consent/licensing, speaker-disjoint splits, WER/CER or intelligibility review. |
| Streaming voice-to-voice and constrained inference | [Project 55](../project_55_ambient_voice_to_voice_health/README.md) | Design baseline only. No latency optimization, quantization or speculative decoding result claimed. Requires measured hardware/network benchmarks. |
| Multimodal data curation and phonetic/audio preprocessing | [Project 56](../project_56_health_ml_data_pipeline/README.md) | Design baseline only; synthetic fixtures planned. Requires data provenance, consent/licensing, PII controls and reproducible manifests. |
| Clinical AI evaluation and regression | [Project 57](../project_57_clinical_eval_harness/README.md) | Design baseline; intended to extend Projects 26, 29, 35 and 44. Synthetic metrics are not clinical validation. |
| Model serving, deployment and operations | [Project 58](../project_58_model_deploy_ops/README.md) | Design baseline only. No vLLM/TGI/Triton production serving or GPU-scale deployment claimed. Requires measured load, observability and rollback evidence. |
| HEP Assist-style API orchestration | [Project 59](../project_59_hep_assist_api_orchestration/README.md) | **Partial D:** FastAPI orchestration with demo bearer roles, fail-closed readiness, evidence/citation gates, retrieved-document injection checks, SQLite metadata audit and bounded process-local idempotency. Not an LMH product. G: OIDC/JWT lifecycle, distributed state, mobile/web client, official API contracts and authorized independent evaluation. |
| Local terminology normalization | [Project 60](../project_60_medical_terminology_normalizer/README.md) | Design baseline only. No approved national terminology corpus claimed; ambiguous mappings require human review. |
| Sovereign AI / government readiness | [Project 61](../project_61_sovereign_ai_eaii_moh/README.md) | Blueprint only. No MoH/EAII collaboration, access, endorsement or deployment claimed. Requires authorized engagement and local deployment rehearsal. |
| Clinical safety guardrails and QA | [Project 62](../project_62_safety_guardrails_clinical_qa/README.md) | **Partial D:** request/response routing, selected multilingual term escalation, retrieved-document injection screening and citation abstention. G: comprehensive adversarial multilingual testing and accountable clinical protocol approval. |
| Low-resource speech benchmark and research | [Project 63](../project_63_low_resource_speech_benchmarks/README.md) | Design baseline only. No public benchmark corpus, paper or open-source community contribution claimed. Requires licensing, annotation and reproducibility. |
| eCHIS integration | [Project 64](../project_64_echis_integration/README.md) | Simulated contract design only, reusing Projects 17, 18 and 37. No live endpoint or government sandbox claimed. |

These additions extend portfolio demonstration scope only. They do not change professional experience evidence or establish that the user has completed the proposed model training, deployment, clinical validation, research publication or government collaboration. Native-speaker feedback must not be represented as independent linguistic certification or clinical approval.


## Implementation update — Projects 52–64

| Capability | Executable portfolio evidence added | Status and remaining gate |
|---|---|---|
| Clinical LLM adaptation | Project 52 experiment validation, LoRA planning and optional local SFT handoff to Project 27 | **Partial D:** local SFT/LoRA/optional QLoRA and DPO trainer code is present, but no model training, QLoRA/DPO execution, online PPO/RLHF or clinical-quality gain is claimed. Requires licensed corpus, local checkpoint, actual run and independent evaluation. |
| Ethiopian ASR | Project 53 consent-aware audio manifest, Unicode WER/CER and local-only CTC adapter | **Partial D:** no real audio benchmark or model fine-tuning. Requires speaker-disjoint licensed corpus and language review. |
| Ethiopian TTS | Project 54 local Coqui adapter and voice-cloning consent gates | **Partial D:** no TTS training/audio generation benchmark. Requires language-compatible local model and consented evaluation. |
| Voice-to-voice | Project 55 async turn orchestration, safety gate and incremental TTS frames | **Partial D:** ASR and text generation are request/response; no full-duplex or latency claim. |
| Multimodal data pipeline | Project 56 permission/provenance checks, content-hash deduplication and speaker-disjoint splits | **Partial D:** metadata only; no patient payloads, augmentation or real dataset ingestion. |
| AI evaluation | Project 57 cross-task action/grounding/unsafe-output metrics and release gate | **Partial D:** synthetic software regression, not clinical accuracy or clinician validation. |
| Model deployment | Project 58 local artifact SHA-256, path control, readiness API, hardened Docker/Kubernetes examples | **Partial D:** no vLLM/TGI/Triton/ONNX inference, GPU load test or production deployment. |
| Application orchestration | Project 59 FastAPI retrieval/model injection, demo bearer roles, source/citation gates, retrieved-document injection screening, SQLite metadata audit and bounded process-local idempotency | **Partial D:** no OIDC/JWT lifecycle, distributed idempotency, model serving, mobile client integration or LMH connection. |
| Terminology | Project 60 Unicode exact-match normalizer and pending/ambiguous/unmapped review path | **Partial D:** synthetic lexicon only; no approved national dictionary or authenticated terminology authority. |
| Sovereign AI | Project 61 fifteen-control deployment readiness assessment | **Blueprint D:** checklist only; no MoH/EAII collaboration, site access or deployment. |
| Safety QA | Project 62 request/response and retrieved-document rules, injection pattern block, escalation and citation allowlist integrated by Projects 55 and 59 | **Partial D:** narrow regex baseline only; not a clinical protocol, exhaustive prompt-injection defense or comprehensive multilingual safety system. |
| Speech benchmarks | Project 63 WER/CER reporting by language/dialect/condition | **Partial D:** hand-authored synthetic transcript fixtures; no waveform benchmark or publication. |
| eCHIS integration | Project 64 strict synthetic contract, idempotent replay/conflict logic and generic FHIR Parameters envelope | **Partial D:** not official eCHIS/FHIR mapping and not connected to a government sandbox. |

These are portfolio-authored demonstrations, not evidence of employment delivery, clinical deployment, national integration or patient outcomes. No professional-experience claim is changed by these code additions.
