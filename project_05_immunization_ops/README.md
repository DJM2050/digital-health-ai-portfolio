# Project 05 — Immunization Session & Defaulter Follow-up Operations

**Status:** Implemented synthetic reference service; repository CI passed, including profile governance, session capacity, booking, attendance, missed-visit and API tests. **Data mode:** synthetic only.

## What it demonstrates
Configuration-driven programme operations: approved schedule-profile metadata, session planning, synthetic appointment booking, attendance capture, missed-visit work queue and aggregate operational indicators.

No Ethiopian immunization schedule or dose interval is embedded. A profile must provide a source reference, named approver, effective date, version and event-code list. This demo records externally approved due dates; it does not calculate clinical eligibility, dose timing, contraindications or catch-up schedules.

## Run

```bash
pip install -r requirements.txt
uvicorn project_05_immunization_ops.api:app --reload --port 8005
```

Create a profile with approved source metadata, create a facility session, book synthetic subjects, and record attendance as attended, missed or cancelled. Query `GET /v1/workqueue/missed?as_of=YYYY-MM-DD` and `GET /v1/indicators`.

## Controls and limitations

- Synthetic subject IDs must begin `SYN-IMM-`; no personal or patient details are accepted.
- Schedule content is configuration-only and requires an externally approved source reference and accountable approver. Placeholder profile codes in tests are not clinical guidance.
- Session capacity, duplicate booking, profile effective date and event-code membership are validated.
- Missed-visit work queue is operational tracking, not a clinical prioritization algorithm.
- No live registry, DHIS2/eCHIS integration, authentication, clinical validation or production deployment is claimed.

Production adoption requires official schedule governance, privacy/security review, identity-backed access, programme approval, field validation and integration testing.
