# Project 32 — Sovereign / On-Prem Deployment & DR Lab

**Status:** Local deployment and SQLite backup/restore verification utilities implemented.

The benchmark creates a disposable synthetic SQLite database, performs SQLite's online backup API, restores to a separate target, computes SHA-256 and checks database integrity. Run `python -m project_32_sovereign_deployment_dr.benchmark`. See [RESTORE_RUNBOOK.md](RESTORE_RUNBOOK.md) for the local recovery procedure.

This does not demonstrate sovereign hosting, Kubernetes hardening, multi-site failover, RPO/RTO attainment, encrypted backups, key custody, immutable storage, network segmentation, high availability or production restore. A real DR exercise must measure restore time and data loss against business-approved objectives, validate application consistency and test a separate failure domain.
