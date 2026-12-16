# Project 13 — Clinical Safety & Hazard Analysis Workbench

**Status:** Implemented synthetic governance reference service; repository CI passed (run 49814296829). **Data mode:** synthetic scenarios only.

## Purpose
Provide a structured hazard log and control-assurance workflow for digital-health product teams. It complements Project 12's content release governance by tracking hazardous situations, potential harms, risk assessments, mitigations, independent control verification and accountable residual-risk decisions.

## Implemented workflow
1. Identify a hazard with a title, hazardous situation, potential harm, affected users, system component and linked requirements.
2. Record an initial and subsequent residual risk assessment using 1–5 severity and likelihood scales.
3. Add preventive, detective, mitigating or recovery controls with named owners.
4. Require independent verification evidence for controls; control owners cannot verify their own work.
5. Route risk acceptance through authorized safety reviewer roles. Critical residual risk cannot be accepted. High residual risk requires the safety committee role. Acceptance requires a rationale and future review-expiry date.
6. Close only a hazard with an accepted risk decision, retaining the closure reference.
7. Maintain a hash-linked audit event stream and an endpoint to verify its integrity.

## Risk matrix
| Score (severity × likelihood) | Band |
|---:|---|
| 1–4 | Low |
| 5–9 | Moderate |
| 10–16 | High |
| 17–25 | Critical |

The numeric matrix is an illustrative governance convention for this demo, not a validated clinical risk model or a substitute for an organization's approved risk methodology.

## Run
```bash
pip install -r requirements.txt
uvicorn project_13_clinical_safety.api:app --host 127.0.0.1 --port 8013
python -m pytest -q project_13_clinical_safety/tests
```

API routes cover hazard creation/listing, assessment, control creation and verification, risk decision, closure, per-hazard audit and global audit-chain verification. Interactive API documentation is available at `/docs`.

## Safety and assurance boundaries
This is a software workflow demonstration, not a clinical safety assessment, clinical decision support system, medical device safety case, hazard classification authority or proof of safety. The sample hazard is synthetic and must not be interpreted as a finding about any real health programme or product.

Risk ratings are entered by a human and are not inferred by the system. Reviewer roles and actor IDs are caller-supplied metadata; the API does not implement identity-backed authentication or authorization. State and audit events are in memory, not durable. The hash chain detects modification within the running process but is not a signed, externally anchored or tamper-proof audit system.

Before operational use, an organization must adopt its own clinical safety standard and risk acceptance policy, appoint qualified accountable safety roles, authenticate and authorize users, persist and independently protect records, define hazard review cadence and escalation SLAs, validate control evidence, and complete clinical, legal, privacy and security review.

## Tests
Tests cover risk bands, invalid scales, hazard assessment, independent control verification, critical/high risk acceptance gates, acceptance expiry, closure, audit-chain tampering detection and strict API schemas.