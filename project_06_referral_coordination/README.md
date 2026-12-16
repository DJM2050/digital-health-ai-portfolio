# Project 06 — Referral & Counter-Referral Coordination

**Status:** Implemented synthetic reference service; repository CI passed, including cross-facility lifecycle, role authorization, duplicate prevention, overdue reconciliation and API tests. **Data mode:** synthetic only.

## Purpose
A cross-facility coordination ledger that complements Project 03's referral lifecycle. It registers an external referral identifier, tracks source and destination systems, validates acknowledgement/receipt/counter-referral handoffs, reconciles status and exposes overdue and event-integrity views.

## Run

```bash
pip install -r requirements.txt
uvicorn project_06_referral_coordination.api:app --reload --port 8006
```

Create a referral using `POST /v1/referrals`, then update it with `POST /v1/referrals/{referral_id}/transitions?event_key=...`. Query `/v1/reconciliation`, `/v1/workqueue/overdue?as_of=...` and `/v1/referrals/{referral_id}/events`. OpenAPI docs: `/docs`.

## Controls and limitations

- Source-system plus external referral ID is unique, preventing duplicate registration.
- Destination facility identity is required for acknowledgement and receipt; counter-referral must originate at the destination.
- State transitions use optimistic version checks and idempotent event keys; event history is hash-chain verifiable.
- Overdue queue is based on the supplied due timestamp, not a clinical urgency score.
- Synthetic data only. No eCHIS, DHIS2, OpenHIM or live facility integration is claimed. Actor identity is caller-supplied, not authenticated.
- This is not a clinical referral guideline or production-grade integration engine.
