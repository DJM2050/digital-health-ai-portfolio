# Project 01 — HEW Assist Product Discovery & Workflow Workbench

<badge>Evidence pack started · Design-stage</badge>

## Objective

Create a traceable product-discovery and workflow specification for a hypothetical frontline Health Extension Worker (HEW) digital assistant. The workbench turns user and programme needs into bounded, testable product requirements before implementation begins.

This is a portfolio design exercise. It is not an LMH product specification, an official Ministry of Health workflow, or evidence that the author built HEP Assist or Extension Essentials.

## Why this project matters

Senior digital-health delivery requires more than selecting a technology stack. It requires translating frontline work, supervision, referral, reporting, connectivity and governance constraints into an implementable backlog with explicit acceptance criteria.

Project 01 establishes that foundation for Projects 02–13 and provides traceability into the existing Projects 35–51.

## Users and stakeholders (illustrative)

| User / stakeholder | Primary need | Design consideration |
|---|---|---|
| Health Extension Worker | Complete assigned tasks and record encounters reliably | Simple workflows, offline operation, local-language content and minimal duplicate entry |
| HEW supervisor | Review workload, overdue follow-up and exceptions | Role-scoped views, transparent status and actionable queues |
| Health centre focal person | Receive and acknowledge referrals | Clear referral lifecycle, acknowledgement and counter-referral status |
| District / woreda programme manager | Monitor aggregate programme performance | Approved indicator definitions, disaggregation and data-quality visibility |
| Regional / national health information team | Maintain consistent reporting and interoperability | Versioned metadata, provenance, reconciliation and governance |
| Clinical/content reviewer | Approve content and workflow changes | Version control, evidence source, effective dates and formal sign-off |
| Implementing partner / product team | Deliver, test and support the product | Prioritized backlog, release gates, training and operational ownership |

## Product principles

1. **Workflow-first:** start from a real user task and its context, not an AI feature.
2. **Offline by design:** core task completion must not depend on continuous connectivity.
3. **Human authority:** the application supports approved workflows; it does not diagnose, prescribe or autonomously decide care.
4. **Minimum necessary data:** collect only fields required for an approved purpose.
5. **Interoperability by contract:** every exchange has a versioned schema, mapping and reconciliation process.
6. **Language quality is governed:** translations require qualified review and version approval.
7. **Traceability:** every requirement links to acceptance evidence and an owner.
8. **Safe failure:** ambiguous, incomplete or invalid records are held for review rather than silently accepted.

## Illustrative end-to-end service blueprint

| Stage | HEW-facing activity | System behavior | Supervisor / facility activity | Failure and recovery |
|---|---|---|---|---|
| Prepare | Sign in while connected; download assigned tasks and approved content | Cache authorized workflow/content versions and expiry metadata | Supervisor assigns work and reviews sync health | Expired credentials or content produce clear re-authentication/update prompts |
| Visit | Select assigned household/person using authorized identifier | Validate role, required fields and local workflow state | Not normally involved in the encounter | App preserves draft locally if interrupted |
| Record | Complete approved form and record follow-up/referral intent | Encrypt local payload, create durable outbox event and idempotency key | — | Invalid fields are highlighted; no silent data loss |
| Escalate | Follow approved referral pathway | Record referral status and receiving facility metadata | Facility acknowledges receipt and updates outcome | Unacknowledged referrals enter an exception queue |
| Synchronize | Resume when connectivity returns | Retry with bounded backoff, idempotent submission and explicit conflict state | Supervisor sees pending/failed/conflict counts | Conflict is reviewable; client does not overwrite server state silently |
| Review | Confirm submission status | Show accepted, pending, rejected or needs-review state | Supervisor reviews exceptions and overdue work | Reconciliation history remains available |
| Learn | Access approved job aid | Verify content version and integrity | Content owner reviews feedback and approves updates | Rollback to last approved content version |

All workflows and actors above are illustrative and require validation with authorized health-system stakeholders before implementation.

## Initial product requirements

| ID | Requirement | Priority | Acceptance evidence | Trace to planned project |
|---|---|---|---|---|
| PR-001 | User can resume an interrupted draft without data loss | Must | Process interruption test restores saved draft | 02, 36 |
| PR-002 | User can complete an approved task while offline | Must | Airplane-mode scenario with persisted local state | 02, 08, 36 |
| PR-003 | Each outbound event has a stable idempotency key | Must | Duplicate submission creates one logical server record | 02, 42 |
| PR-004 | Sync state is explicit and understandable | Must | UI/API states cover pending, accepted, rejected and conflict | 02, 07, 42 |
| PR-005 | Invalid or incomplete records are not silently submitted | Must | Negative validation tests | 02, 33 |
| PR-006 | Referral lifecycle is traceable from initiation to acknowledgement | Should | Referral state-transition and reconciliation tests | 06 |
| PR-007 | Content has source, version, reviewer and effective date | Must | Content approval and rollback test | 10, 12 |
| PR-008 | Supervisor views are role-scoped | Must | Authorization matrix and negative RBAC tests | 07, 30 |
| PR-009 | Data exchange uses versioned contracts | Must | Contract compatibility and schema-change tests | 14–18 |
| PR-010 | Analytics expose completeness and timeliness limitations | Should | Synthetic indicator reconciliation report | 20, 23 |
| PR-011 | User-facing language content is reviewed before release | Must | Reviewer approval record and language QA checklist | 10, 34 |
| PR-012 | System records auditable state changes without exposing sensitive payloads in logs | Must | Audit test confirms metadata only | 09, 30, 31 |

## Non-functional requirements to validate

| Attribute | Initial target / test approach |
|---|---|
| Offline continuity | Complete the approved core task flow with network disabled |
| Data durability | Draft and outbox survive process termination and device restart |
| Sync correctness | Duplicate, delayed, out-of-order and conflicting events are tested |
| Security | Least privilege, encrypted local storage, secure credential lifecycle and payload-free logs |
| Accessibility | Readable labels, touch targets, keyboard/screen-reader review and low-literacy usability testing |
| Localization | Qualified review of each supported language; do not infer translation correctness from string presence |
| Performance | Measure startup, form interaction, sync throughput and API p50/p95 under documented test conditions |
| Operability | Structured health checks, correlation IDs, actionable errors and documented recovery |
| Interoperability | Profile-aware validation and versioned contract tests before any external exchange |
| Clinical safety | Approved clinical content, hazard review and escalation pathway before any care-related operational use |

No numerical performance target is claimed until a device class, network profile and user task are agreed and measured.

## Initial backlog (product increments)

### Increment 0 — Discovery and governance
- Validate user groups and workflows with authorized domain stakeholders.
- Confirm product scope, exclusions, data classification and decision owners.
- Approve a workflow glossary and requirement traceability register.

### Increment 1 — Offline task foundation
- Implement task and encounter state model.
- Add local draft persistence and validation.
- Add durable outbox and idempotent sync contract.
- Test process death, duplicate submission and network interruption.

### Increment 2 — Referral and supervision
- Add referral state transitions and acknowledgement.
- Add supervisor exception queue and role-based access.
- Add audit history and reconciliation.

### Increment 3 — Content and interoperability
- Add approved, versioned job-aid bundles.
- Add contract validation for approved exchange formats.
- Add content rollback and data-quality reporting.

## Risks and controls

| Risk | Control |
|---|---|
| Designing around assumed rather than observed HEW workflows | Conduct structured discovery and obtain stakeholder validation before implementation |
| Clinical content is incomplete, outdated or mistranslated | Named content owner, source provenance, qualified review, version and expiry |
| Offline records are lost or duplicated | Durable local persistence, outbox, idempotency, replay and recovery tests |
| Sensitive data appears in logs or analytics | Synthetic-only portfolio data, data minimization and payload-free audit |
| Interoperability is overstated | Explicitly simulated adapters until authorized sandbox contract tests pass |
| AI feature becomes an unapproved clinical decision tool | Keep initial scope to approved information access; prohibit diagnosis, triage and prescribing |
| Adoption is weak | Co-design, usability testing, ToT materials, feedback loop and supervisor engagement |

## Definition of done

Project 01 is complete as a discovery pack when:
- Stakeholder and workflow assumptions are explicitly listed.
- Product charter and scope boundaries are reviewed.
- Requirements have unique IDs, priorities, owners and acceptance criteria.
- Workflow states and exception paths are documented.
- Privacy, security, accessibility and clinical-safety questions have named reviewers.
- A delivery backlog is traceable to Projects 02–13.
- Review comments and decisions are recorded.

It is **not** complete as a field-validated product until authorized HEW/user research and clinical/government approvals occur.

## Runnable requirements-register validator

The initial product-discovery pack includes a small standard-library Python validator for the machine-readable requirement register.

From the repository root:

```powershell
python -m unittest project_01_hew_product_discovery.tests.test_validate -v
python project_01_hew_product_discovery/validate.py
```

The validator checks the register schema version, synthetic-data classification, required fields, unique requirement IDs, priority values and non-empty acceptance evidence. It intentionally does not judge whether a requirement is clinically correct, sufficiently complete or approved by stakeholders.

Current register: [requirements.json](requirements.json). The automated tests cover the valid register, duplicate IDs, missing acceptance criteria, non-synthetic classification and unsupported priority values.

## Relationship to existing portfolio

- Project 36 provides the current Android offline-first reference implementation.
- Project 42 provides a durable sync API reference.
- Project 37 provides a limited interoperability sandbox.
- Projects 44 and 12 are planned content/localization complements.
- Project 51 demonstrates a separate integrated operational workflow.

Project 01 defines product needs and acceptance evidence; it does not claim these existing components already satisfy every requirement.

## Next implementation step

Build Project 02 as a testable workflow engine using synthetic task definitions, explicit state transitions, draft persistence and deterministic validation. Reuse Project 36/42 contracts where appropriate rather than creating a competing sync stack.
