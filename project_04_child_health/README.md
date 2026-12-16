# Project 04 — Child Health & Integrated Community Case Workflow

**Status:** Implemented synthetic reference service; repository CI passed, including child-health lifecycle, role-boundary, idempotency, version and hash-chain tests. **Data mode:** synthetic only.

## Scope
This service demonstrates child-health case coordination: contact and assessment event capture, human-entered escalation requests, facility handoff, follow-up scheduling and case closure. It does not calculate danger signs, diagnose, triage, recommend treatment or determine clinical urgency.

The escalation action is a workflow flag entered by an authorized human using a separately approved protocol. The software records who requested it, the event time and an optional non-clinical reference code; it does not collect free-text clinical notes or infer the decision.

## Run

```bash
pip install -r requirements.txt
uvicorn project_04_child_health.api:app --reload --port 8004
```

Create a synthetic case using a subject ID beginning `SYN-CH-`, then use `POST /v1/cases/{case_id}/transitions` to request escalation, record facility handoff, schedule follow-up or close a case. Every transition requires an idempotency key and expected version. The timeline endpoint exposes a SHA-256 hash-chain integrity check. OpenAPI docs: `/docs`.

## Controls and limitations

- Synthetic subject identifiers only; no names, dates of birth, phone numbers, addresses or patient notes.
- Append-only event timeline with idempotency, optimistic concurrency and tamper-evidence verification.
- Field-worker, facility-worker and supervisor transition permissions are enforced at the workflow layer. The demonstration actor identity is caller-supplied, not authenticated.
- This is not an approved Ethiopian HEP/IMNCI protocol or clinical decision-support system. It does not implement clinical danger-sign criteria, thresholds, referral recommendations, immunization schedules or treatment guidance.
- No DHIS2/eCHIS integration, authentication, encryption-at-rest key management, tenant isolation, clinical validation or production deployment is claimed.

Production adoption requires approved clinical/programme specifications, privacy and security review, identity-backed authorization, interoperability mapping, field testing and operational assurance.
