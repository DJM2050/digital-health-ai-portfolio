# Project 61 — Sovereign AI Deployment & Government Readiness Blueprint

**Status: machine-readable sovereign deployment evidence checklist implemented; no government deployment or collaboration claimed.**

## Implemented

- Fifteen-control readiness matrix covering residency, egress, encryption, secrets, image signatures, scanning, RBAC, backup/restore, offline installation, monitoring, runbooks and approvals.
- Fail-closed readiness decision with missing control IDs.
- Example local-lab deployment profile.
- Synthetic benchmark and tests.

## Run

```bash
python -m pytest -q project_61_sovereign_ai_eaii_moh/tests
python -m project_61_sovereign_ai_eaii_moh.benchmark
```

## Not implemented / release gates

No Ministry of Health or Ethiopian Artificial Intelligence Institute engagement, endorsement, infrastructure access, national standards approval, GPU installation or on-prem service deployment. The checklist is a portfolio governance tool, not a certification. Actual topology, data residency, encryption controls, capacity and accreditation requirements must be agreed with authorized system owners and security/data-controller stakeholders.

**Evidence boundary:** local design and control assessment only.
