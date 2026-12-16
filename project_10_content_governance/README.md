# Project 10 — Multilingual Health Content Governance Studio

**Status:** Implemented synthetic reference service; repository CI passed (run 49805999560). **Data mode:** synthetic only.

## Purpose
Govern versioned source content and Amharic/Afaan Oromoo/English translations through independent review and controlled publication. This complements Project 44 multilingual retrieval and Project 08 offline bundle signing: Project 10 governs the content lifecycle; it does not replace translation evaluation or distribution.

## Implemented workflow
1. Create a source item with title, language, content, provenance reference and accountable author.
2. Submit source content for independent clinical/content review. Authors cannot approve their own source.
3. Add target-language translations only after source approval.
4. Submit translations for independent language or clinical review. Translators cannot approve their own work.
5. Publish only approved language variants. A source revision increments the version and invalidates prior translations and publication state.
6. Maintain a preferred-term glossary with source provenance and duplicate-term controls.
7. Retain an append-only in-memory workflow event history.

Supported language codes are English (`en`), Amharic (`am`) and Afaan Oromoo (`om`).

## Run
```bash
pip install -r requirements.txt
uvicorn project_10_content_governance.api:app --host 127.0.0.1 --port 8010
python -m pytest -q project_10_content_governance/tests
```

The API exposes `/v1/content`, source submit/review endpoints, translation create/submit/review endpoints, `/publish`, `/v1/glossary` and a content audit endpoint. OpenAPI is available at `/docs`.

## Governance and safety boundaries
The service does not translate content, score translation quality, validate clinical accuracy, establish official terminology, or approve an Ethiopian clinical protocol. A human reviewer role is a workflow label, not identity-backed authorization. The registry and audit history are in memory, not durable or tamper-proof. Glossary versions are local sequence numbers, not a centrally governed terminology release. Content is synthetic; no patient data is accepted or required.

Operational use requires qualified local-language reviewers, clinical/programme owners, approved source references, identity-backed role authorization, durable audit storage, retention controls, privacy/security review, accessibility testing and integration with an authorized content distribution channel. Do not interpret an approved workflow state as proof of translation or clinical correctness.

## Tests
Tests cover independent source approval, role boundaries, translation lifecycle, publish gates, source revision invalidation, glossary uniqueness, strict API schemas and audit event recording.