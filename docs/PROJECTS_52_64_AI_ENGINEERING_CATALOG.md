# Projects 52–64 — Applied Health AI/ML Engineering Programme

**Purpose:** extend the existing Digital Health AI & Engineering Portfolio with a focused engineering track covering clinical-language model adaptation, Ethiopian speech technologies, multimodal data engineering, evaluation, deployment, safety, sovereign AI and interoperability.

**Status convention:** the 13 projects were initially registered as design baselines and have since advanced to executable software baselines described in the implementation update below. This does not establish model fine-tuning, ASR/TTS training, GPU serving, clinical validation, national deployment or government collaboration.

## Programme architecture

```mermaid
flowchart LR
  DATA[56 Data pipeline] --> TERM[60 Terminology]
  DATA --> LLM[52 Clinical LLM]
  DATA --> ASR[53 ASR]
  DATA --> TTS[54 TTS]
  ASR --> V2V[55 Voice-to-voice]
  LLM --> V2V
  TTS --> V2V
  TERM --> LLM
  TERM --> ASR
  EVAL[57 Evaluation harness] --> LLM
  EVAL --> ASR
  EVAL --> TTS
  EVAL --> V2V
  SAFE[62 Safety and QA] --> EVAL
  LLM --> SERVE[58 Model operations]
  ASR --> SERVE
  TTS --> SERVE
  SERVE --> API[59 API orchestration]
  API --> ECHIS[64 eCHIS adapter]
  SOV[61 Sovereign AI] --> SERVE
  BENCH[63 Speech benchmarks] --> ASR
  BENCH --> TTS
```

## Catalogue

### Project 52 — Clinical LLM Adaptation & Preference-Evaluation Lab

**Directory:** [`project_52_clinical_llm_finetune/`](../project_52_clinical_llm_finetune/README.md)  
**Scope:** Open-weight model selection, reproducible LoRA/QLoRA experiments, optional DPO research track, prompt/data governance, terminology-aware task evaluation and clinician-feedback workflow.  
**Implementation status:** Experiment planning, local-only architecture-aware SFT/LoRA/QLoRA training, and local DPO trainer with reviewer/rights/leakage gates implemented; no training run claimed.  
**Acceptance:** Model/adapter provenance; frozen train/validation/test split; leakage checks; baseline vs adapted comparison; resource/VRAM log; model card; rollback; clinician review protocol.  
**Claim boundary:** Fine-tuned a named model only after an actual run, with base revision, dataset provenance, hyperparameters, measured evaluation and independent review. Never imply clinical reasoning or safe diagnosis from benchmark scores.

### Project 53 — Ethiopian Low-Resource ASR Adaptation Lab

**Directory:** [`project_53_ethiopian_asr_finetune/`](../project_53_ethiopian_asr_finetune/README.md)  
**Scope:** Audio dataset governance, speech preprocessing, language/dialect metadata, Whisper/SeamlessM4T/MMS adapter experiments, code-switch-aware transcription and WER/CER evaluation.  
**Implementation status:** Permission-aware metadata, speaker splits and baseline tooling implemented; no real data or training run claimed.  
**Acceptance:** Consent/licence register; speaker-disjoint splits; sampling/normalization audit; WER/CER by language, dialect and condition; code-switch slices; human adjudication; model card.  
**Claim boundary:** Report fine-tuning only after training and held-out evaluation. Native-speaker review is not equivalent to a representative speech corpus or independent linguistic certification.

### Project 54 — Ethiopian Multilingual TTS Adaptation Lab

**Directory:** [`project_54_ethiopian_tts_finetune/`](../project_54_ethiopian_tts_finetune/README.md)  
**Scope:** Text/audio alignment, pronunciation lexicons, speaker consent, VITS/XTTS experiment boundary, synthesis quality, intelligibility and streaming-ready inference interface.  
**Implementation status:** Local synthesis adapter and voice consent gates implemented; no training or audio generation benchmark claimed.  
**Acceptance:** Speaker consent and withdrawal; text normalization; held-out speakers; intelligibility and pronunciation review; latency/RTF; artifact and voice-safety checks.  
**Claim boundary:** Claim fine-tuning only with training logs, consent evidence, held-out evaluation and listener review. Streaming optimization needs measured end-to-end latency.

### Project 55 — Low-Latency Voice-to-Voice Health Interaction Lab

**Directory:** [`project_55_ambient_voice_to_voice_health/`](../project_55_ambient_voice_to_voice_health/README.md)  
**Scope:** Streaming audio orchestration across ASR, bounded language service and TTS; interruption handling, buffering, quantization/inference profiles and degraded-network behavior.  
**Implementation status:** Executable software baseline and project-level tests are present; see the implementation update at the end of this catalogue for the exact implemented boundary and remaining gates.  
**Acceptance:** Measure first-audio latency, end-to-end p50/p95, real-time factor, packet loss, interruption recovery, memory/CPU/GPU and network profiles; test safe fallback.  
**Claim boundary:** Do not claim speculative decoding or quantization gains without a measured comparison on named hardware and model versions.

### Project 56 — Health AI Multimodal Data Engineering Pipeline

**Directory:** [`project_56_health_ml_data_pipeline/`](../project_56_health_ml_data_pipeline/README.md)  
**Scope:** Ingestion and curation contracts for synthetic clinical text and consented speech; quality checks, augmentation lineage, phonetic/transcription metadata and dataset versioning.  
**Implementation status:** Executable software baseline and project-level tests are present; see the implementation update at the end of this catalogue for the exact implemented boundary and remaining gates.  
**Acceptance:** Schema validation; duplicate and corruption detection; PII screening; provenance; augmentation lineage; split integrity; reproducible manifests and deletion workflow.  
**Claim boundary:** Describe dataset scale and modalities only from actual manifests. Do not imply access to national or employer health datasets.

### Project 57 — Clinical AI Evaluation & Regression Harness

**Directory:** [`project_57_clinical_eval_harness/`](../project_57_clinical_eval_harness/README.md)  
**Scope:** A common evaluation contract for grounded LLM responses, ASR, TTS and terminology; safety, abstention, subgroup, regression and reviewer adjudication reporting.  
**Implementation status:** Executable software baseline and project-level tests are present; see the implementation update at the end of this catalogue for the exact implemented boundary and remaining gates.  
**Acceptance:** Versioned datasets; deterministic replay; task-specific metrics; false-safe/unsafe analysis; language slices; confidence intervals where sample sizes permit; release gate and report provenance.  
**Claim boundary:** Do not call synthetic task accuracy clinical accuracy. Clinical validation requires approved protocols, qualified reviewers and representative data.

### Project 58 — AI Model Serving, MLOps & Deployment Operations Lab

**Directory:** [`project_58_model_deploy_ops/`](../project_58_model_deploy_ops/README.md)  
**Scope:** Model packaging, inference API, GPU/CPU profiles, serving adapters for vLLM/TGI/Triton/ONNX Runtime, container orchestration, observability and rollback.  
**Implementation status:** Executable software baseline and project-level tests are present; see the implementation update at the end of this catalogue for the exact implemented boundary and remaining gates.  
**Acceptance:** Reproducible image; model checksum; readiness/liveness; load and concurrency tests; p50/p95 throughput/latency; resource telemetry; autoscaling/rollback runbook; SBOM.  
**Claim boundary:** Name only the serving backends actually executed. Kubernetes manifests alone do not prove a scaled deployment.

### Project 59 — HEP Assist-Style API & Application Orchestration Reference

**Directory:** [`project_59_hep_assist_api_orchestration/`](../project_59_hep_assist_api_orchestration/README.md)  
**Scope:** API scaffolding and orchestration boundary connecting identity, workflow context, retrieval/model services, safety policy, audit metadata and mobile/web clients.  
**Implementation status:** Executable software baseline and project-level tests are present; see the implementation update at the end of this catalogue for the exact implemented boundary and remaining gates.  
**Acceptance:** OpenAPI contract; RBAC and negative tests; timeout/retry budgets; correlation IDs; payload minimization; idempotency; client contract tests; safe abstention.  
**Claim boundary:** Use “HEP Assist-style reference integration” rather than claiming HEP Assist development or LMH system access.

### Project 60 — Amharic & Afaan Oromoo Health Terminology Normalization Workbench

**Directory:** [`project_60_medical_terminology_normalizer/`](../project_60_medical_terminology_normalizer/README.md)  
**Scope:** Versioned local lexicons, orthographic variants, regional idioms, synonym candidates, ambiguity handling and human-reviewed mappings to approved terminology codes.  
**Implementation status:** Executable software baseline and project-level tests are present; see the implementation update at the end of this catalogue for the exact implemented boundary and remaining gates.  
**Acceptance:** Unicode normalization tests; exact/fuzzy/ambiguous/unmapped outcomes; reviewer provenance; terminology versioning; regression corpus; no silent mapping of uncertain terms.  
**Claim boundary:** Native-speaker contribution supports candidate review, not clinical terminology authority. Do not claim a validated national terminology set.

### Project 61 — Sovereign AI Deployment & Government Readiness Blueprint

**Directory:** [`project_61_sovereign_ai_eaii_moh/`](../project_61_sovereign_ai_eaii_moh/README.md)  
**Scope:** On-prem/hybrid reference topology, infrastructure sizing, model/data residency controls, secure operations, standards mapping, capacity building and handover documentation.  
**Implementation status:** Executable software baseline and project-level tests are present; see the implementation update at the end of this catalogue for the exact implemented boundary and remaining gates.  
**Acceptance:** Threat model; data-flow/residency map; capacity assumptions; offline installation rehearsal; backup/restore; supply-chain evidence; operator runbooks; training materials.  
**Claim boundary:** State collaboration only with documented authorization, named counterpart, approved scope and verifiable delivery records.

### Project 62 — Clinical QA, Safety Guardrails & Human Oversight Test Lab

**Directory:** [`project_62_safety_guardrails_clinical_qa/`](../project_62_safety_guardrails_clinical_qa/README.md)  
**Scope:** Policy enforcement and test cases for clinical-protocol boundaries, unsafe requests, prompt injection, unsupported claims, escalation, content versioning and QA/UAT.  
**Implementation status:** Executable software baseline and project-level tests are present; see the implementation update at the end of this catalogue for the exact implemented boundary and remaining gates.  
**Acceptance:** Hazard-to-control traceability; adversarial and regression suite; fail-closed behavior; escalation coverage; reviewer sign-off; release checklist; incident and rollback path.  
**Claim boundary:** Do not describe as clinically validated guardrails without protocol-owner approval and independent clinical evaluation.

### Project 63 — Low-Resource Ethiopian Speech Benchmark & Research Toolkit

**Directory:** [`project_63_low_resource_speech_benchmarks/`](../project_63_low_resource_speech_benchmarks/README.md)  
**Scope:** Open evaluation scripts and benchmark methodology for Amharic, Afaan Oromoo and Tigrinya speech tasks, with dialect, domain, noise and code-switch metadata.  
**Implementation status:** Executable software baseline and project-level tests are present; see the implementation update at the end of this catalogue for the exact implemented boundary and remaining gates.  
**Acceptance:** Reproducible splits; benchmark card; WER/CER by language and slice; annotation protocol; inter-annotator agreement; licensing and privacy review; reproducible baseline.  
**Claim boundary:** Claim open-source contribution/publication only after public release, attribution, reproducibility and accepted publication or documented community adoption.

### Project 64 — eCHIS Interoperability Adapter & Contract Test Lab

**Directory:** [`project_64_echis_integration/`](../project_64_echis_integration/README.md)  
**Scope:** Versioned adapter boundary, payload mapping, validation, authentication placeholders, retry/idempotency and reconciliation for frontline digital-health workflows.  
**Implementation status:** Executable software baseline and project-level tests are present; see the implementation update at the end of this catalogue for the exact implemented boundary and remaining gates.  
**Acceptance:** Versioned schemas; positive/negative fixtures; mapping register; identity and consent boundary; idempotent replay; error quarantine; authorized sandbox evidence.  
**Claim boundary:** Use “eCHIS-compatible prototype” until official specifications, access, security review and government acceptance are evidenced.

## Delivery sequence

| Wave | Projects | Exit criteria |
|---|---|---|
| A — Data and language foundations | 56, 60, 63 | Licensed/consented data, provenance, normalization, benchmark protocol |
| B — Model and speech experiments | 52, 53, 54 | Reproducible baselines, actual training evidence where feasible, held-out evaluation |
| C — Real-time application layer | 55, 59 | Streaming/API contracts, safety policy, latency and resilience measurements |
| D — Quality, safety and operations | 57, 62, 58 | Regression gates, hazard traceability, serving evidence, rollback and monitoring |
| E — Sovereign deployment and interoperability | 61, 64 | Local deployment rehearsal, approved contracts, security review and authorized sandbox validation |

## Cross-project engineering rules

- Never use identifiable patient data in this public repository. Use synthetic data or appropriately licensed/consented datasets.
- Separate professional experience (P), portfolio demonstration (D) and unverified target capability (G).
- Do not claim fine-tuning, DPO/RLHF, ASR/TTS training, quantization gains, speculative decoding, GPU scale, clinical accuracy or latency improvements without reproducible artifacts and measurements.
- Do not imply Last Mile Health, Ministry of Health or EAII collaboration, endorsement, access or deployment without documentary evidence.
- Native-speaker review can contribute language feedback; it is not a substitute for representative datasets, independent linguistic review or clinical approval.
- Clinical protocols, terminology mappings and decision-support behavior require accountable clinical governance and authorized reviewers.
- Projects 52–64 extend rather than replace Projects 01–51. Reuse existing evaluation, safety, interoperability and platform foundations; avoid duplicate implementations.


## Implementation update — executable baseline status

Projects 52–64 now include source modules and project-level tests. Their implemented boundaries are summarized below; none is a claim of training or clinical release:

| Project | Code and test evidence | Still gated |
|---|---|---|
| 52 | Experiment manifest validation, architecture-aware local SFT/LoRA/QLoRA trainer, separate DPO trainer with permissioned reviewer evidence and split leakage checks | Training run, trained model/adapter, online PPO/RLHF, clinical validation |
| 53 | Audio metadata validation, Unicode WER/CER, local-only CTC inference adapter | Representative audio, fine-tuning, accent/dialect evaluation |
| 54 | Generic/cloned voice request validation, explicit cloning consent, local Coqui adapter | TTS fine-tuning and quality evaluation |
| 55 | Consent-gated async orchestration and incremental TTS output events | Full-duplex audio, latency and network optimization |
| 56 | Permissioned manifest, content hash and speaker-disjoint split | Real data, payload processing and augmentation |
| 57 | Multi-task regression metrics, unsafe response release block | Clinician-adjudicated reference standard |
| 58 | Artifact checksum, readiness API and hardened container/Kubernetes examples | Real serving backend and GPU/load evaluation |
| 59 | FastAPI retrieval/model orchestration, citation gate, abstention, replay conflict | Production auth, persistent audit, client integration |
| 60 | Unicode normalization and exact/ambiguous/unmapped terminology workflow | Approved medical terminology corpus and reviewer identity |
| 61 | Fifteen-control sovereign readiness checklist | Authorized infrastructure and institutional approvals |
| 62 | Pattern-based safety routing, source requirement and response citation check | Qualified clinical protocol review and multilingual red-team |
| 63 | Slice-level WER/CER transcript scoring | Recorded audio model benchmarking and research publication |
| 64 | Synthetic event contract, SQLite-backed durable idempotency/restart recovery, Project 17 mock-contract bridge and generic FHIR Parameters metadata envelope | Official eCHIS contract, encryption/access controls and authorized sandbox |

Use the [open-source health AI benchmark](OPEN_SOURCE_HEALTH_AI_BENCHMARK.md) for comparative design review. Label this work **D — portfolio demonstration**, not **P — professional deployment**.
