# Recommended release security gates

1. Secret scanning on every commit and full-history scan before release.
2. SAST and Python lint/type checks with reviewed suppressions.
3. Dependency lockfile, vulnerability scan and documented exception expiry.
4. Container and IaC scan; minimal non-root images and pinned base digests.
5. Generate CycloneDX SBOM; attach artifact digest and provenance.
6. Require tests, security-owner review and signed release approval.
7. Preserve scan reports, SBOM, build provenance and exception register.
8. Do not deploy on critical/high unresolved findings without explicit risk acceptance.

The repository's basic utility demonstrates inventory shape only. It is not a substitute for the listed security tools.
