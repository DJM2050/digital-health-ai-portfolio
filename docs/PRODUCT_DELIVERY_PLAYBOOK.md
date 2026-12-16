# Senior Manager, Digital Health — Product Delivery Playbook

This is a **portfolio simulation** of the delivery controls expected for a digital-health product team. It is not a claim that these ceremonies, artifacts or product decisions were used at Last Mile Health or in a Ministry of Health programme.

## 1. Product objective

Demonstrate a safe, maintainable digital workflow for a community health worker (CHW/HEW) operating with intermittent connectivity. The reference solution combines:

- Project 36: Android offline workflow capture and a durable synchronization outbox.
- Project 35: API-based service boundary and a synthetic public-health knowledge assistant.
- A future interoperability sandbox: versioned FHIR/HL7/DHIS2 contracts and explicitly simulated eCHIS exchange.

The initial scope is workflow capture and synchronization, not clinical decision support.

## 2. Product principles

1. **Frontline-first:** minimize steps, support interrupted work, and test on representative low-cost devices.
2. **Offline by design:** local work must survive process termination and network loss; synchronization must be idempotent.
3. **Safety by default:** no diagnosis, triage, prescribing or autonomous care recommendations.
4. **Interoperability by contract:** versioned schemas, validation, explicit mappings and traceable failures.
5. **Privacy by design:** synthetic data in this portfolio; least privilege, encryption, auditability and retention controls before any real deployment.
6. **Evidence-led releases:** acceptance tests, security review, user feedback and rollback criteria are release gates.

## 3. Stakeholders and decision rights (reference RACI)

| Work item | Product owner | Engineering lead | Clinical / public-health lead | Data protection / security | Field representatives |
|---|---|---|---|---|---|
| Product outcomes and priority | A/R | C | C | I | C |
| HEW workflow and content approval | C | C | A/R | I | R/C |
| Architecture and implementation | C | A/R | C | C | I |
| Clinical safety and content sign-off | I | C | A/R | C | C |
| Privacy/security approval | I | R | C | A | I |
| UAT and field acceptance | A | R | C | C | R |
| Release decision | A | R | C | C | C |

A = accountable; R = responsible; C = consulted; I = informed. Actual governance must be agreed with the employing organization and relevant government authorities.

## 4. Example two-sprint plan

Assumption: a small cross-functional team, two-week sprints. This is an illustrative planning baseline, not a historical delivery record.

### Sprint 1 — Reliable offline capture

**Goal:** capture a synthetic HEW encounter offline and retain it safely on the device.

Candidate stories:
- As a health worker, I can create and save a synthetic visit without network access.
- As a health worker, I can close and reopen the app without losing an unsynchronized visit.
- As a supervisor, I can identify locally queued, synchronized, conflicted and failed records in a future review interface.
- As an engineer, I can trace a record using a stable identifier without exposing personal data in logs.

Acceptance criteria:
- Local record and outbox entry are committed atomically.
- Payload encryption uses a device-protected key.
- A process restart does not discard queued work.
- Validation errors are actionable and do not silently drop data.
- Tests cover persistence, encryption boundary and state transitions.

### Sprint 2 — Controlled synchronization

**Goal:** transmit queued synthetic records to a controlled test service with safe retry semantics.

Candidate stories:
- As a health worker, I can submit queued records when connectivity returns.
- As a system, I can retry transient failures without creating duplicate records.
- As a supervisor, I can see that a record requires conflict review rather than silently overwriting another version.
- As an engineer, I can diagnose failed synchronization through correlation IDs and sanitized audit events.

Acceptance criteria:
- Requests carry a stable idempotency key.
- Duplicate delivery does not create a second server-side record in the test service.
- Network and server transient failures are retryable.
- Conflicts are explicit and preserved for review.
- Authentication expiry, authorization failure and permanent validation errors are not retried indefinitely.
- Integration tests cover replay, timeout, conflict and server error scenarios.

## 5. Definition of Ready

A story is ready when:
- The user/problem and expected outcome are clear.
- Workflow owner and relevant clinical/public-health reviewer are identified.
- Acceptance criteria and negative cases are testable.
- Data classification, privacy and security implications are documented.
- Dependencies, API/schema changes and rollout implications are known.
- UX copy and localization needs are identified.
- No unresolved clinical or regulatory assumption is hidden in the implementation.

## 6. Definition of Done

A story is done only when:
- Code is reviewed and merged through the agreed branch policy.
- Unit, integration and relevant end-to-end tests pass.
- Security and privacy checks are complete for the change.
- Accessibility and localization implications are reviewed.
- API/schema documentation and operational notes are updated.
- Telemetry and audit events are safe and useful.
- Product owner and relevant domain reviewer accept the outcome.
- Known limitations and rollback steps are documented.

## 7. Quality engineering and release gates

| Gate | Minimum evidence |
|---|---|
| Functional | Acceptance tests for primary and negative workflows |
| Offline resilience | Airplane-mode, process-kill, restart and delayed-sync tests |
| Data integrity | Idempotency, duplicate, conflict and reconciliation tests |
| Security | Threat model, dependency scan, secrets scan, authorization and encryption review |
| Privacy | Data inventory, minimization, retention, access and audit review |
| Interoperability | Contract tests, schema/profile validation and mapping-error report |
| Performance | Startup, local query, sync throughput and battery/network impact on target devices |
| Usability | Moderated task testing with representative health workers; language review |
| Release | Versioned artifact, deployment checklist, monitoring, support owner and rollback plan |

A green build is necessary but not sufficient for release. Clinical governance, government authorization, security approval and field acceptance are independent gates.

## 8. Delivery cadence

- Weekly product/engineering/domain review for scope, dependencies and decisions.
- Sprint planning with capacity and risk review.
- Short daily coordination focused on blockers and cross-team dependencies.
- Mid-sprint demonstration to product and domain stakeholders.
- Sprint review with evidence against acceptance criteria.
- Retrospective with owners and due dates for improvement actions.
- Monthly steering review for roadmap, budget, partner dependencies, risks and outcome measures.

## 9. Example delivery measures

Track outcome and quality rather than story points alone:
- Successful task completion rate in observed usability sessions.
- Median time to complete key HEW workflows.
- Percentage of records retained after app restart and prolonged offline periods.
- Sync success rate, retry volume, duplicate prevention and conflict age.
- Crash-free sessions and app startup time on target devices.
- Defect escape rate and time to resolve critical/high-severity defects.
- Training completion, competency assessment and post-training task success.
- Data completeness and validation error rate.

Targets must be baselined with users and programme owners; do not invent performance targets before measurement.

## 10. Field validation and Training of Trainers

Before a pilot:
1. Co-design workflow and language with HEWs, supervisors and relevant public-health experts.
2. Validate content and terminology with authorized domain owners.
3. Test with representative devices, connectivity conditions and accessibility needs.
4. Train supervisors and facilitators; use teach-back and observed task demonstrations.
5. Capture feedback, issues and adoption barriers through an approved process.
6. Reassess after the pilot and document decisions before expanding scope.

Training evidence should include curriculum, facilitator guide, attendance, competency assessment, teach-back results and follow-up coaching. This playbook is a proposed method, not proof of completed LMH training.

## 11. Risk register — initial examples

| Risk | Impact | Mitigation / control |
|---|---|---|
| Intermittent connectivity causes lost or duplicated work | High | Durable outbox, idempotency, replay and recovery tests |
| Conflicting updates overwrite valid records | High | Explicit conflict state, review queue and reconciliation |
| Incorrect or unapproved health content | Critical | Domain-owner approval, versioning, content provenance and withdrawal process |
| Sensitive data exposed on device or in logs | Critical | Data minimization, encryption, access controls, safe logging and security testing |
| Integration contract changes break exchange | High | Versioned contracts, contract tests, compatibility policy and monitoring |
| Low adoption due to workflow/language mismatch | High | Participatory design, localization review, usability testing and feedback loop |
| Model output is mistaken for clinical advice | Critical | Non-clinical scope, abstention, clear UX boundaries, evaluation and human governance |

## 12. Donor / partner technical narrative — sample outline

A credible concept note should state:
- The service-delivery problem and evidence base.
- Intended users and co-design approach.
- Scope, exclusions and theory of change.
- Architecture, interoperability and government alignment assumptions.
- Data protection, clinical safety and AI governance.
- Implementation phases, partner responsibilities and dependencies.
- Monitoring, evaluation, learning and outcome indicators.
- Sustainability, local capacity transfer and operating costs.
- Risks, mitigations, budget assumptions and exit/transition plan.

Do not represent a sample outline as a submitted grant proposal, funded project or donor partnership.

## 13. Current portfolio status

- Project 35 is a synthetic FastAPI reference service; its retrieval is lexical and its DHIS2/eCHIS adapters are stubs.
- Project 36 is an initial Kotlin Android offline-first demonstration. Python CI and Android CI pass for the recorded commit, but there is no production sync backend, identity provider, conflict-resolution service or field validation.
- This playbook is planning documentation. It does not claim a live product team, actual sprint delivery or user acceptance.

All demonstrations use synthetic data. Never place real patient information, government credentials or employer-confidential material in this repository.
