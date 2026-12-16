# Project 12 — Clinical Content Versioning & Approval Registry

**Status:** Implemented synthetic reference service; CI validation pending. **Data mode:** synthetic only.

## Purpose
Add release-management controls beyond Project 10's editorial and translation workflow: immutable content snapshots, independent approval references, effective-date windows, scheduled activation, retirement, current-release resolution and audited rollback.

## Implemented controls
- Create immutable release records with content identity/version, language, source provenance, author and effective dates.
- Calculate a SHA-256 digest over the release payload. No mutation endpoint is provided; revisions are new releases.
- Require independent approval by a permitted content-governance or clinical-content-owner reviewer.
- Resolve the currently effective approved release by content identifier and language.
- Support scheduled activation and automatic activation when a consumer resolves content at/after its effective date.
- Retire releases and roll back to a previously approved release with actor and reason recorded.
- Provide per-release event history and strict FastAPI request schemas.

## Run
```bash
pip install -r requirements.txt
uvicorn project_12_clinical_content_registry.api:app --host 127.0.0.1 --port 8012
python -m pytest -q project_12_clinical_content_registry/tests
```

API endpoints include `/v1/releases`, submit/review/activate/retire actions, `/v1/content/{content_id}/{language}/current`, rollback and `/v1/releases/{release_id}/audit`.

## Relationship to Project 10
Project 10 governs authoring and translation review. Project 12 governs immutable release snapshots and their effective lifecycle. This repository does not yet implement a live adapter that imports Project 10 records; integration should pass a verified approved-content snapshot and preserve its source content ID, version, language review references and provenance.

## Safety and governance limits
This is not a clinical guideline repository, clinical decision support system or proof of clinical correctness. Approval roles and approval references are caller-supplied metadata, not identity-backed authorization or cryptographic signatures. The registry and audit history are in-memory and not durable. The digest detects payload changes but does not authenticate a publisher. Rollback is an operational release control and must be governed by an authorized change process. Only synthetic examples are included.

Before operational use, implement identity-backed authorization, durable append-only audit, signed release manifests, key management, conflict/overlap policy, controlled import from Project 10, retention rules, tested backup/restore and formal clinical/content-owner approval.