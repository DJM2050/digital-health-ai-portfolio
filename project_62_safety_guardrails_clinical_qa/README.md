# Project 62 — Clinical QA, Safety Guardrails & Human Oversight Test Lab

**Status: deterministic request/response routing baseline and regression tests implemented; not clinically validated.**

## Implemented

- Prompt-injection and exfiltration pattern blocking.
- Escalation of selected clinical-decision and medication requests.
- Source-evidence requirement for limited informational responses.
- Citation allowlist check and abstention on missing/unapproved citations.
- English rules plus a small set of Amharic/Afaan Oromoo terms; explicit policy version.
- Synthetic benchmark and tests.

## Run

```bash
python -m pytest -q project_62_safety_guardrails_clinical_qa/tests
python -m project_62_safety_guardrails_clinical_qa.benchmark
```

## Not implemented / release gates

This is a narrow regular-expression baseline. It is not a clinical protocol, comprehensive multilingual classifier, prompt-injection proof, medical safety guarantee or replacement for Projects 13/29 clinical hazard and red-team processes. It can miss paraphrases, code-switching and dialectal requests, and can over-escalate benign language. A qualified clinical owner must approve protocols and escalation rules; independent, adversarial, multilingual testing is required.

**Default:** clinical decisions remain outside system authority and require accountable human review.
