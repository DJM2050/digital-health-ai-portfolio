# Project 31 — Digital Health DevSecOps & Software Supply Chain

**Status:** SBOM and basic secret-pattern utility implemented; security scanning remains layered and environment-dependent.

Generates a CycloneDX 1.5 dependency inventory from requirements.txt and a simple pattern-based scan. CI includes unit tests and a benchmark artifact. Run `python -m project_31_devsecops_supply_chain.benchmark`.

The separate [security workflow](../../.github/workflows/security-supply-chain.yml) runs Bandit and pip-audit and uploads reports. Those scans are advisory/non-blocking and must be reviewed; they are not release authorization. The custom scan is not Gitleaks, Semgrep, CodeQL, container scanning or signed build provenance. Production release gates should add pinned actions, dependency review, SAST, secret scanning, pip-audit, container/IaC scanning, signed attestations, SBOM publication, protected environments and vulnerability SLAs. A clean custom scan is not a security certification.
