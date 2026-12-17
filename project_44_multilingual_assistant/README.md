# Project 44 — Offline-First Multilingual Frontline Assistant

A small, runnable reference implementation for language-explicit, source-attributed frontline health-information retrieval in English, Amharic and Afaan Oromoo. The demo is deliberately retrieval-first: it does not generate clinical advice or make decisions.

## Implemented

- Explicit language selection (en, am, om); no unreliable automatic language inference.
- Unicode NFC normalization, language-specific stopword filtering and lightweight lexical retrieval.
- Source-linked answers with content review status and confidence score.
- Fail-closed abstention when no sufficiently supported match is found.
- Deterministic routing for emergency-escalation and personal-information guardrails.
- Exportable offline JSON content pack with SHA-256 integrity verification.
- FastAPI endpoints for health status and query submission.
- Per-language smoke evaluation plus a separately reported challenge suite for Unicode normalization, whitespace/punctuation, code-switching, negation and lexical variants. The challenge suite is author-curated and deliberately reports known failures rather than hiding them.

## Run locally

From the repository root:

    python -m project_44_multilingual_assistant.evaluate
    python -m pytest -q project_44_multilingual_assistant/tests
    uvicorn project_44_multilingual_assistant.api:app --host 127.0.0.1 --port 8044

Example request:

    curl -X POST http://127.0.0.1:8044/v1/query \
      -H "Content-Type: application/json" \
      -d '{"language":"am","query":"ወደ ጤና ተቋም ለመሄድ ዝግጅት"}'

## Offline content pack

Use export_content_pack(path) to write a self-contained JSON pack and load_content_pack(path) to verify its SHA-256 digest before use. The digest detects accidental or unauthorized modification; it is not a digital signature and does not establish publisher identity. A production distribution process needs signed manifests, key rotation, version rollback protection and managed content approvals.

## Evaluation and language-review workflow

Run `python -m project_44_multilingual_assistant.evaluate` to produce a JSON report with separate English, Amharic and Afaan Oromoo results for baseline smoke cases and challenge probes. The challenge suite makes code-switching, negation, normalization and lexical-variant behavior visible. It is not an independent held-out dataset, representative corpus or clinical benchmark. Do not tune the system against these fixtures and describe the scores as independent validation.

The portfolio owner is a native speaker of Amharic and Afaan Oromoo and can contribute first-pass scenario authoring, terminology discussion and language review. Record this as contributor review, not independent approval. A qualified independent bilingual reviewer and a relevant public-health/clinical reviewer must approve operational content. See [Content Review Register](CONTENT_REVIEW.md) and the [Ethiopian Local-Language Health AI Validation Protocol](../../docs/ETHIOPIAN_LOCAL_LANGUAGE_HEALTH_AI_VALIDATION_PROTOCOL.md).

## Safety, language and deployment boundaries

- All content is illustrative reference material. Amharic and Afaan Oromoo strings are draft translations requiring qualified local-language and public-health review before any use.
- This is not a clinical decision-support system, triage tool, diagnosis engine or substitute for a health professional.
- The emergency message is a conservative escalation statement; local emergency pathways must be verified and localized.
- No patient-identifiable data should be submitted. Authentication, authorization, encryption in transit, durable audit, rate limiting and security testing are not implemented in this demo API.
- Retrieval is lexical, not an LLM, vector database or speech interface. There is no speech-to-text, text-to-speech, audio model, offline mobile integration, national health-system integration or field deployment.
- The benchmark is small and hand-authored. It is not a language-quality, clinical-safety, usability or fairness evaluation.
- No translation should be represented as approved until signed off by qualified local reviewers.

## Vacancy relevance

Demonstrates multilingual NLP foundations, low-connectivity content packaging, API engineering, source attribution, abstention, privacy guardrails, evaluation and software quality. It is a synthetic engineering demonstration—not proof of production use with health extension workers.
