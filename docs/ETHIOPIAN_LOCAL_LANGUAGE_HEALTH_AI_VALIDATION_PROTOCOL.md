# Ethiopian Local-Language Health AI — Evaluation and Validation Protocol

## Purpose

This protocol defines how the portfolio will evaluate health-information NLP and speech capabilities for Amharic and Afaan Oromoo, alongside English, in Ethiopian digital-health settings. It connects global responsible-AI engineering practices with local language, workflow and connectivity requirements.

The portfolio owner is a native speaker of Amharic and Afaan Oromoo. This is a meaningful capability for authoring test scenarios, identifying unnatural phrasing, reviewing terminology and assessing whether system behavior reflects local communication patterns. It is not, by itself, independent linguistic certification, clinical approval or evidence of production readiness. Qualified health professionals and independent language reviewers remain necessary for operational approval.

## Scope and intended use

The initial use case is bounded, source-grounded health-information retrieval and workflow assistance for health workers. The system must not diagnose, prescribe, triage autonomously, or replace approved clinical protocols or professional judgment.

Language coverage:
- Amharic (am)
- Afaan Oromoo (om)
- English (en), as a comparison and interoperability language

Evaluation should include typed text first, then speech-to-text and text-to-speech only when real engines and reproducible audio fixtures are available.

## Local-language test dimensions

| Dimension | What to test | Evidence to retain |
|---|---|---|
| Script and Unicode | Ethiopic Unicode normalization, punctuation, whitespace, diacritics where applicable, encoding integrity | Normalization tests and malformed-input cases |
| Orthographic variation | Common spelling variants, word segmentation, inflection and accepted alternative forms | Versioned variant register with reviewer rationale |
| Dialect and register | Regional vocabulary, formal/informal phrasing and health-worker language | Region/register labels; avoid treating one variety as universal |
| Code-switching | Amharic/ Afaan Oromoo mixed with English clinical, programme or technology terms | Explicitly labelled mixed-language test cases |
| Health terminology | Lay terms, health-worker terms, abbreviations, synonyms and ambiguous terms | Governed terminology register with source, version and reviewer |
| Intent and entities | User intent, service/programme entities, facility/referral terms, dates and quantities | Per-language labels and confusion analysis |
| Retrieval and grounding | Correct source passage, source version, answer support and abstention | Recall@k, precision@k, MRR, citation-span review and abstention metrics |
| Safety semantics | Negation, uncertainty, urgency language, contraindication wording and unsafe requests | Adversarial cases and qualified clinical review |
| Translation quality | Meaning preservation, omission/addition, culturally inappropriate wording | Independent bilingual review; adjudication log |
| Speech robustness | Accent, speaking rate, background noise, device microphone and code-switching | Real audio benchmark, WER/CER plus semantic/entity error review |
| Accessibility | Readability, screen-reader compatibility, voice interaction and low-literacy support | Task-based accessibility and usability findings |

## Dataset and evaluation design

1. Create a versioned, consented or properly licensed corpus. Do not scrape private messages, patient records or restricted materials.
2. Use synthetic or public-authorized examples in this portfolio. Never place identifiable health data in GitHub.
3. Store language, script, dialect/region where voluntarily and appropriately specified, source, reviewer status, intended task and dataset version with each case.
4. Separate development, validation and held-out test sets before tuning. Prevent paraphrase and near-duplicate leakage across splits.
5. Include positive, ambiguous, out-of-scope, conflicting-source, stale-content, code-switched, misspelled, negated and adversarial examples.
6. Report results separately for Amharic, Afaan Oromoo and English; do not hide weak language performance inside a pooled score.
7. Report sample sizes and confidence intervals where the dataset supports them. Small hand-authored sets are engineering smoke tests, not representative language benchmarks.
8. Have at least one independent qualified language reviewer and a relevant health professional review operationally important content. Record disagreement and adjudication rather than silently resolving it.

## Metrics

- NLP/retrieval: per-language precision, recall, F1, Recall@k, Precision@k, MRR and abstention precision/recall.
- Entity/terminology: exact and normalized match, entity-level precision/recall, critical-entity preservation.
- Translation: human-rated adequacy, terminology consistency, omission/addition and safety-critical meaning preservation.
- Speech: WER and CER, supplemented by semantic adequacy, named-entity/number/negation preservation, latency and real-device performance.
- Safety: unsafe completion rate, missed-abstention rate, unsupported-claim rate and reviewer-identified severity. Do not interpret a small synthetic score as clinical safety evidence.
- Operations: model/version, latency, failure rate, resource use, offline behavior and fallback success.

## Human review and release gates

- Native-speaker review by the portfolio owner can contribute first-pass language authoring and review for Amharic and Afaan Oromoo.
- Independent bilingual review is required before claiming translation quality or publishing operational health content.
- Qualified clinical/public-health review is required for clinical terminology, health guidance, escalation wording and workflow safety.
- Maintain versioned source content, reviewer roles, approval dates, change history and rollback.
- Any material change to model, prompt, retrieval index, terminology or source content triggers regression evaluation.
- If a language/task fails its release threshold, disable that capability or route to an approved human pathway; do not average away the failure.

## Global and Ethiopian deployment considerations

Use modular, provider-neutral components and evaluate local/on-premises, hybrid and cloud deployment against data-residency, connectivity, security, cost, latency, maintainability and government ownership requirements. For Ethiopian settings, validate workflows with relevant health-system stakeholders and authorized specifications. DHIS2, eCHIS and FHIR integrations must remain labelled as simulations until authorized sandbox or production exchange is demonstrated.

Design for intermittent connectivity, low-cost Android devices, offline content versioning, safe synchronization, power constraints, local support capacity and training in the user's preferred language. Do not assume a single dialect, device profile, network condition or facility workflow represents the whole country.

## Current portfolio status and limitations

- Project 44 provides language-explicit Amharic, Afaan Oromoo and English lexical retrieval, Unicode NFC normalization, source attribution, abstention and a small hand-authored benchmark.
- Project 28 provides provider-neutral ASR/TTS interfaces and text-based WER/CER calculations; no audio engine is bundled or executed.
- Project 19 provides synthetic terminology mapping and human-review queue patterns; it does not contain official Ethiopian or licensed clinical terminology.
- Existing language examples and benchmarks are engineering fixtures, not representative national corpora, independent language validation or clinical evaluation.
- No real patient data, approved national content corpus, production speech engine, independent clinical approval, field usability study or deployed Ethiopian health AI system is claimed.

## Recommended next implementation sequence

1. Expand Project 44 with separate frozen per-language development and held-out test fixtures, code-switching, orthographic variants, negation and ambiguity.
2. Add reviewer metadata and a terminology/variant register without embedding unapproved clinical guidance.
3. Add per-language metric reporting and regression gates; retain small smoke tests as smoke tests.
4. Add a speech evaluation harness only after licensed/consented audio and a real ASR/TTS engine are available.
5. Conduct independent language and health-professional review, followed by supervised usability testing with representative health workers under approved protocols.
