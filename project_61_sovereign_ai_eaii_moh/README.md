# Project 61 — Sovereign AI Deployment & Government Readiness Blueprint

**Status: machine-readable sovereign deployment evidence checklist implemented; no government deployment or collaboration claimed.**

## Implemented

- Fifteen-control readiness matrix covering residency, egress, encryption, secrets, image signatures, scanning, RBAC, backup/restore, offline installation, monitoring, runbooks and approvals.
- Allowlisted offline deployment bundle creation, verification and no-overwrite installation with provenance/licence checks and per-file SHA-256. Integrity is not a digital signature.
- Explicit allowlist-based air-gap bundle builder with path/symlink containment, secret/database/private-key exclusions, redistribution-rights gates, per-file SHA-256 manifest and archive verification.
- Bundle verifier rejects links/devices, traversal, duplicate paths, extra files and checksum changes; integrity is not a digital signature.
- Fail-closed readiness decision with missing control IDs.
- Example local-lab deployment profile.
- Synthetic benchmark and tests.

## Run

```bash
python -m pytest -q project_61_sovereign_ai_eaii_moh/tests
python -m project_61_sovereign_ai_eaii_moh.benchmark

# Build and verify an approved air-gap bundle
python -m project_61_sovereign_ai_eaii_moh.bundle_cli build ./bundle-source ./bundle-manifest.json ./sovereign-ai-lab.tar.gz
python -m project_61_sovereign_ai_eaii_moh.bundle_cli verify ./sovereign-ai-lab.tar.gz
python -m project_61_sovereign_ai_eaii_moh.install_cli ./sovereign-ai-lab.tar.gz ./offline-install
```

## Not implemented / release gates

No Ministry of Health or Ethiopian Artificial Intelligence Institute engagement, endorsement, infrastructure access, national standards approval, GPU installation or on-prem service deployment. The checklist is a portfolio governance tool, not a certification. Actual topology, data residency, encryption controls, capacity and accreditation requirements must be agreed with authorized system owners and security/data-controller stakeholders.

**Evidence boundary:** local design and control assessment only.
