# Project 33 — End-to-End QA, UAT & Field Simulation Harness

**Status:** Deterministic contract-level field scenarios implemented; physical field/UAT execution not performed.

Covers offline replay, version conflict, downstream partial failure, privacy preflight and low-connectivity recovery invariants. Generates machine-readable test evidence. Run `python -m project_33_qa_field_simulation.benchmark`. See [TEST_STRATEGY.md](TEST_STRATEGY.md) for test layers, defect severity and exit gates.

These are scenario assertions, not proof that Android devices, field workers, facilities or live services passed UAT. Before release, execute on representative low-end devices and networks; record tester role, build, environment, evidence, defects, severity, retest, accessibility, language review and formal acceptance.
