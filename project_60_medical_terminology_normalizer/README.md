# Project 60 — Amharic & Afaan Oromoo Health Terminology Normalization Workbench

**Status: Unicode-safe exact alias lookup, explicit ambiguity handling and reviewer/provenance gate implemented.** Synthetic lexicon examples only.

## Implemented

- Unicode NFC normalization and whitespace canonicalization.
- Exact approved-alias match.
- Distinct ambiguous and unmapped outcomes; no automatic guessing.
- Candidate addition stays pending unless reviewer, source provenance and explicit approval are supplied.
- FastAPI endpoints and tests.
- Source-system code resolution delegates to Project 19's existing versioned crosswalk and review queue; Project 60 does not create a duplicate code-map registry.

## Run

```bash
python -m pytest -q project_60_medical_terminology_normalizer/tests
python -m project_60_medical_terminology_normalizer.benchmark
```

## Not implemented / release gates

No fuzzy/phonetic search, approved medical dictionary, Ethiopian national terminology mapping, ICD/SNOMED/LOINC licence integration or external terminology-server connection. Project 19 code mappings remain synthetic and are reused as an internal portfolio service. Reviewer IDs are caller-supplied metadata, not authenticated identities. No mapping is clinically approved by this repository. Add role-backed review, versioned lifecycle, deprecation semantics, bilingual clinician/terminologist approval and regression tests before use.

**Evidence boundary:** native-speaker review can propose candidate aliases; it cannot alone certify clinical equivalence.
