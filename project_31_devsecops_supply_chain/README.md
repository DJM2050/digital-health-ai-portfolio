# Project 31 — Digital Health DevSecOps & Software Supply Chain

**Status:** SBOM and basic secret-pattern utility implemented; security scanning remains layered and environment-dependent.

Generates a CycloneDX 1.5 dependency inventory from requirements.txt and a simple pattern-based scan. CI includes unit tests and a benchmark artifact. Run `python -m project_31_devsecops_supply_chain.benchmark`.

The custom scan is not Gitleaks, Bandit, Semgrep, CodeQL, dependency vulnerability analysis or container scanning. Production release gates should add pinned actions, dependency review, SAST, secret scanning, pip-audit, container/IaC scanning, signed attestations, SBOM publication, protected environments and vulnerability SLAs. A clean custom scan is not a security certification.
