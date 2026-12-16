# Project 03 — Maternal & Newborn Continuity Workflow Simulator

**Status:** Implemented synthetic reference service; repository CI passed, including continuity, referral lifecycle, idempotency, role-boundary and hash-chain tests. **Data mode:** synthetic only.

## What it demonstrates
A small service for recording continuity-of-care milestones and tracking referral handoffs across community and facility roles. It is designed as an engineering demonstration of event capture, traceability and referral status—not as a maternal/newborn clinical pathway or decision-support tool.

Supported event categories include antenatal contact recorded, birth event recorded, postnatal contact recorded, newborn contact recorded, care handoff recorded and follow-up recorded. Referral status moves through issued, acknowledged, completed or cancelled under explicit transition rules.

## Run locally

```bash
pip install -r requirements.txt
uvicorn project_03_mnh_continuity.api:app --reload --port 8003
```

Create a synthetic case:

```bash
curl -X POST http://127.0.0.1:8003/v1/cases -H "Content-Type: application/json" -d '{"synthetic_subject_id":"SYN-MNH-0001","facility_code":"FIC-001"}'
```

Record a milestone with the returned case ID:

```bash
curl -X POST http://127.0.0.1:8003/v1/cases/CASE_ID/events -H "Content-Type: application/json" -H "Idempotency-Key: demo-mnh-event-001" -d '{"event_type":"antenatal_contact_recorded","occurred_at":"2026-01-01T09:00:00+03:00","actor_id":"hew-demo","actor_role":"hew"}'
```

Issue a referral using `POST /v1/cases/{case_id}/referrals`, then update it using `POST /v1/referrals/{referral_id}/transitions`. Inspect `GET /v1/cases/{case_id}/timeline` for the event history and hash-chain integrity result. OpenAPI documentation is at `/docs`.

## Engineering controls

- Synthetic identifiers must start with `SYN-`; no names, phone numbers, addresses, free-text clinical notes or real patient identifiers are accepted by the API schema.
- Event records are append-only through the service API, idempotent by event key and linked by a SHA-256 hash chain for tamper-evidence demonstration.
- Referral updates enforce role boundaries, version checks and terminal states.
- Timestamps must be timezone-aware ISO-8601 values.
- Timeline integrity is verifiable by recomputing the hash chain.

## Explicit non-goals and limitations

This is not an approved Ethiopian Ministry of Health or eCHIS workflow, clinical guideline, maternal/newborn decision support, triage algorithm, danger-sign detector or referral prioritization model. It does not specify clinical schedules, thresholds, interventions or medical advice. It does not connect to DHIS2, eCHIS, OpenHIM or live facility systems. Actor roles are caller-supplied demonstration values, not authenticated authorization. The hash chain is tamper-evident, not a substitute for signed audit records, secure key management, database access controls or immutable external logging. Do not use real health data or expose this demo as a production service.

Production readiness would require approved clinical and programme workflows, privacy impact assessment, identity-backed authorization, threat modelling, security testing, interoperability mapping, field validation, operational monitoring and disaster-recovery exercises.
