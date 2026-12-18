# Open-Source Health AI Engineering Benchmark

**Review date:** 18 December 2026  
**Purpose:** compare the portfolio with mature open-source projects across clinical LLMs, speech, model serving, health applications and interoperability. This is a functional reference set, not a claim that these repositories are directly comparable in maturity or scope.

## Ten core community references

Repository star/fork counts are snapshots retrieved from GitHub repository metadata on the review date; they change over time. Selection balances community signal with direct relevance to the Projects 52–64 programme.

| Area | Community repository | Stars at review | Relevant engineering patterns | Application to this portfolio |
|---|---|---:|---|---|
| General ASR foundation | [openai/whisper](https://github.com/openai/whisper) | 115,064 | Reproducible ASR inference, model/task interfaces, decoding and evaluation workflows | Project 53 uses a local-only ASR adapter boundary and text metric suite. Whisper is a baseline candidate, not proof of Amharic/Oromo performance. |
| LLM inference and serving | [vllm-project/vllm](https://github.com/vllm-project/vllm) | 99,105 | High-throughput inference, memory-aware serving, continuous batching and quantization | Project 58 defines artifact and runtime gates; actual vLLM execution and GPU benchmarking remain future work. |
| TTS engineering | [coqui-ai/TTS](https://github.com/coqui-ai/TTS) | 46,346 | Modular TTS toolkit, local model/config loading, synthesis APIs and voice tooling | Project 54 has a local Coqui adapter and explicit consent checks. Ethiopian-language checkpoint quality still requires evaluation. |
| Healthcare AI framework | [Project-MONAI/MONAI](https://github.com/Project-MONAI/MONAI) | 8,922 | Reusable healthcare AI components, standardized training/evaluation workflows and research-to-engineering structure | Reuse the discipline of reproducible experiment definitions and evaluation; MONAI is an imaging toolkit and is not a substitute for the language/speech stack here. |
| Developer-first healthcare/FHIR platform | [medplum/medplum](https://github.com/medplum/medplum) | 2,876 | FHIR-first developer platform, API-oriented healthcare application architecture and integration primitives | Strengthen the boundary between HEP Assist-style application orchestration and standards-compliant health resources; no Medplum server is deployed here. |
| FHIR API/server implementation | [hapifhir/hapi-fhir](https://github.com/hapifhir/hapi-fhir) | 2,469 | HL7 FHIR Java APIs, client/server infrastructure and conformance-oriented implementation | Projects 37 and 64 remain narrow structural/contract demos. Adopt official FHIR libraries and profiles for real conformance rather than growing a home-built validator. |
| Medical LLM adaptation | [epfLLM/meditron](https://github.com/epfLLM/meditron) | 2,224 | Curated data, continued pretraining, model adaptation, evaluation and model cards | Project 52 adds pinned model/dataset provenance and an explicit training gate. Meditron's own warning against clinical use without extensive alignment/testing is reflected in the release boundary. |
| Open medical record platform | [openmrs/openmrs-core](https://github.com/openmrs/openmrs-core) | 2,027 | Modular API platform, extensibility, developer documentation and community governance | The portfolio should integrate through versioned APIs and contracts instead of recreating a full EMR. No OpenMRS integration is claimed. |
| Verifier-guided medical reasoning research | [FreedomIntelligence/HuatuoGPT-o1](https://github.com/FreedomIntelligence/HuatuoGPT-o1) | 1,377 | SFT plus verifier-guided reasoning/RL, separate data and evaluation stages | Project 52 keeps SFT and DPO/RL distinct. The upstream approach is a research reference; its model/data languages and permissions do not establish suitability for Ethiopian languages. |
| Offline-first frontline health platform | [medic/cht-core](https://github.com/medic/cht-core) | 570 | Offline-first community health application framework, role/workflow support and field-oriented application primitives | Projects 36 and 59 should be judged against reliable offline workflows, constrained connectivity and operator usability, not only AI features. Respect its AGPL-3.0 licence before considering code reuse. |

## Specialized references with high relevance

| Area | Repository/resource | Observed community signal | Why it matters |
|---|---|---:|---|
| Clinical AI evaluation | [MedARC-AI/Medmarks](https://github.com/MedARC-AI/Medmarks) | 68 stars, 45 forks | Organizes multiple medical benchmarks into verifiable, open-ended and training-capable subsets. Project 57 adopts the principle of task-specific test suites and separate release gates; benchmark datasets must be independently licence-reviewed. |
| African speech data discovery | [AfriSpeech/afrispeech-selector](https://github.com/AfriSpeech/afrispeech-selector) | 16 stars, 8 forks | Dataset-selection tooling for African languages; repository describes selection across hundreds of language varieties and public corpora. Project 56/63 should integrate dataset inventory, source licence, speaker consent and split provenance before any training. |
| Health information systems / aggregate exchange | [dhis2/dhis2-core](https://github.com/dhis2/dhis2-core) | 364 stars, 413 forks | Mature REST API, metadata model, data capture, validation and analytics. Projects 16, 37 and 64 should rely on authorized API contracts and metadata exchange, not imitate DHIS2 internals. |

## Additional high-value community references

The following repositories materially improve the Ethiopian-language and offline health-system comparison. They are treated as reference implementations and data-discovery sources, not as code or model assets copied into this portfolio.

| Area | Repository | Observed public evidence | Engineering implications |
|---|---|---|---|
| African multilingual ASR | [AfriSpeech/africa-whisper](https://github.com/AfriSpeech/africa-whisper) | Whisper Large-v3-Turbo adaptation for hundreds of African languages; publishes WER/CER and training checkpoint information | Project 53 should benchmark language-specific and dialect-specific error, not rely on a generic multilingual claim. Compare checkpoint licensing and exact Amharic/Oromo coverage before use. |
| African speech corpus discovery | [AfriSpeech/afrispeech-selector](https://github.com/AfriSpeech/afrispeech-selector) | Dataset selector spanning several public African speech corpora, with source-level provenance and license caveats | Project 56 should import dataset metadata and source references while preserving upstream terms; do not mirror or redistribute audio by default. |
| African-language G2P and orthography | [AfriSpeech/africa-g2p](https://github.com/AfriSpeech/africa-g2p) | Grapheme-to-phoneme and orthography tooling across hundreds of African languages | Project 53/54/63 should explicitly separate native-script transcription, Latin transliteration and phonetic/IPA representations. |
| Offline FHIR-native mobile health | [OpenSRP/fhircore](https://github.com/OpenSRP/fhircore) | Kotlin Android, offline-capable workflows, FHIR resources and WHO Smart Guidelines | Project 36 should be benchmarked against FHIR-native mobile architecture and reliable offline data lifecycle, not just local persistence and background sync. |
| End-to-end open clinical LLM research | [EPFLiGHT/FullyOpenMeditron](https://github.com/EPFLiGHT/FullyOpenMeditron) | Reproducible data generation, training and evaluation pipeline with clinician-audited evaluation protocol | Project 52/57 should retain dataset lineage, training reproducibility, reviewer evidence and independent evaluation as separate release artifacts. |

## Comparative findings and changes made

### 1. Model adaptation must be reproducible, not just a LoRA configuration

Meditron and HuatuoGPT-o1 show that medical model adaptation involves data curation, training stages, evaluation and release limitations. Project 52 now records the model identifier/revision, licence, dataset-manifest digest, language scope, objective, permission and evaluation-split boundary. It has a local-only SFT handoff to Project 27. No trained model, QLoRA run, DPO run or clinical gain is claimed.

### 2. Speech engineering begins with data rights and language slices

Whisper and Coqui supply mature model/toolkit patterns, while AfriSpeech highlights the importance of discovering African-language speech resources. Projects 53, 54, 56 and 63 now validate audio provenance, consent, speaker identity, language/condition slices and Unicode-normalized text scoring. Current benchmark fixtures are synthetic text, not waveform evaluation. A separate model-training run remains gated on a representative licensed/consented corpus and compute.

An Ethiopian model resource that may be evaluated separately is [badrex/Ethio-ASR](https://huggingface.co/collections/badrex/ethio-asr). Its model collection includes Amharic, Afaan Oromoo and Tigrinya variants; the published multilingual model card indicates CC-BY-NC-4.0. That licence is non-commercial and must not be treated as generally available for commercial deployment. Review each checkpoint's own card and licence.

### 3. Evaluation has to be independent of the system being tested

Medmarks uses multiple task environments rather than a single aggregate score. Project 57 now provides a shared task schema for LLM, ASR, TTS, terminology and voice, explicitly blocks release on unsafe test outcomes, and refuses to label synthetic action-match rates as clinical accuracy. Projects 26, 29 and 62 provide complementary retrieval, adversarial and policy checks. Clinical validation still requires a cleared dataset, qualified reviewers and accountable protocol owners.

### 4. Serving and application integration should be replaceable

vLLM demonstrates the value of a specialized inference engine; Medplum and HAPI FHIR show why healthcare APIs and standards should remain first-class. Project 58 now checks local artifact integrity and deployment prerequisites, while Project 59 composes providers and checks source citations. No vLLM/TGI/Triton/ONNX serving deployment or external health-platform integration is claimed.

### 5. Low-connectivity workflow remains a differentiator

CHT Core and OpenMRS are established application platforms. The portfolio should complement, not replace, such systems: Project 36 offers a bounded Android offline-sync demonstration; Projects 37/64 cover limited interoperability contract boundaries; Project 59 provides API orchestration. Project 36 emulator runtime acceptance is still deferred.

## Optimizations prioritized in the implementation

| Priority | Improvement | Implemented evidence | Remaining validation |
|---|---|---|---|
| P0 | Data governance and leakage control | Project 56 permissioned manifest, digest deduplication and speaker-disjoint split | Real corpus inventory, consent/licence audit, secure storage, deletion and annotation review |
| P0 | Cross-task safety and evaluation | Projects 57 and 62; source/citation gate in Project 59 | Independent clinical review, robust multilingual adversarial suite and approved protocols |
| P1 | Modular local speech providers | Projects 53 and 54 local-only adapters | Real model compatibility tests, audio benchmarks and model fine-tuning |
| P1 | Reproducible model experimentation | Project 52 plan validation and Project 27 SFT handoff | Executed experiment with local model, hardware logs, training artifacts and held-out results |
| P1 | Deployment integrity | Project 58 checksum verification, readiness API, hardened deployment examples | Actual image build/publish/sign, runtime backend, load tests and rollback rehearsal |
| P1 | Terminology review and API integration | Projects 60 and 64 exact/ambiguous/unmapped resolution and idempotent mock contract | Official terminology/contract access, authenticated reviewers, durable store and sandbox testing |
| P2 | Sovereign operation readiness | Project 61 control matrix | Authorized local installation, security approval, data-controller approval and restore evidence |

## Gaps that must not be hidden

- No representative Ethiopian clinical text/audio corpus is included.
- No model weights are stored in this public repository.
- No actual Projects 52–54 model fine-tuning or speech generation/transcription result is claimed.
- Project 55 is turn-based with incremental TTS frames, not full-duplex low-latency streaming.
- Project 57 is a software regression harness, not a clinical reference-standard benchmark.
- Project 58 does not yet run vLLM, TGI, Triton or ONNX Runtime.
- Project 59 has process-local idempotency and in-memory audit metadata; production identity and persistence are absent.
- Project 60 contains no approved national medical terminology.
- Project 61 is a readiness checklist, not a sovereign installation or MoH/EAII collaboration.
- Project 62 is a narrow pattern-based baseline, not a complete multilingual clinical guardrail.
- Project 63 evaluates transcript text fixtures, not recorded speech.
- Project 64 is not an official eCHIS schema or live integration.

## Reuse and licensing policy

This review adapts publicly documented engineering patterns; it does not copy source files or model weights from these repositories. Before adding code, dependencies, datasets or weights, check the exact repository, model and dataset licence, attribution requirements, commercial-use restrictions, data-use conditions and any upstream notices. In particular, CHT's AGPL-3.0, Coqui TTS's MPL-2.0 and the Ethio-ASR model collection's stated CC-BY-NC-4.0 require specific legal/licensing review for the intended distribution and use.
