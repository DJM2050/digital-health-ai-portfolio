# Project 33 — QA, UAT and field validation strategy

## Test layers
- Unit: deterministic business rules, input validation and state transitions.
- API contract: schemas, authentication, authorization, idempotency and error semantics.
- Integration: Android sync, FHIR/HL7/DHIS2 adapters and incident/programme workflows using authorized sandboxes.
- Resilience: airplane mode, interrupted transfer, duplicate replay, clock skew, dependency outage, recovery and storage exhaustion.
- Security/privacy: role boundaries, sensitive-field rejection, logging, device loss and secret rotation.
- Accessibility/localization: screen-reader flow, low literacy, font scaling, Amharic/Afaan Oromoo/Tigrinya review by qualified speakers.
- Field UAT: representative HEWs, supervisors, facilities, devices and connectivity profiles under approved research/operational protocols.

## Defect severity
- S0 Critical: safety/privacy breach, data corruption, privilege escalation or unrecoverable service outage.
- S1 High: core workflow blocked, silent data loss, invalid referral handoff or broken recovery.
- S2 Medium: material usability or non-critical functional defect with workaround.
- S3 Low: cosmetic or low-impact issue.

## Exit gates
All S0/S1 defects closed; S2 exceptions accepted by product owner; traceability to requirements; regression suite green; accessibility and language review complete; privacy/security review approved; UAT sign-off recorded; rollback and support ownership confirmed.

No field UAT or clinical acceptance is claimed by the synthetic scenario runner.
