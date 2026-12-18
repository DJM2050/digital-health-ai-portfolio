# Project 62 — Clinical QA, Safety Guardrails & Human Oversight Test Lab

**Status: deterministic request/response routing and retrieved-evidence inspection baseline implemented; not clinically validated.**

## Implemented

- Prompt-injection and exfiltration pattern blocking for request text and retrieved documents.
- Escalation of selected English and limited Amharic/Afaan Oromoo clinical-decision and medication phrases.
- Source-evidence requirement for limited informational responses.
- Retrieved-document checks: source ID and text must be present; documents matching the injection patterns are withheld from the model context.
- Citation allowlist checks; missing, malformed or unapproved citations lead to abstention.
- Response screening for selected clinical-decision and injection patterns.
- Explicit policy version, synthetic benchmark and regression tests.
- Integration into Project 55 voice orchestration and Project 59 API orchestration.

## Run

```bash
python -m pytest -q project_62_safety_guardrails_clinical_qa/tests
python -m project_62_safety_guardrails_clinical_qa.benchmark
```

## Not implemented / release gates

This remains a narrow regular-expression baseline. It is not a clinical protocol, comprehensive multilingual classifier, prompt-injection proof, medical safety guarantee or replacement for Projects 13/29 clinical hazard and red-team processes. It can miss paraphrases, code-switching, dialectal requests, encoded instructions and indirect prompt injection; it can also over-escalate benign content. It does not evaluate whether cited material entails a model claim. A qualified clinical owner must approve protocols and escalation rules; independent, adversarial, multilingual testing is required.

**Default:** clinical decisions remain outside system authority and require accountable human review. Safety checks do not certify model outputs as clinically correct.
