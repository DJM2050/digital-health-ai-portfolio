# Integrated Digital Health Portfolio Architecture

## Objective

Demonstrate how a senior technical leader would architect, deliver, govern and operate frontline digital-health applications similar in problem space to HEP Assist and Extension Essentials. The design emphasizes low-connectivity workflows, national interoperability, AI safety, data quality and sustainable government ownership.

This is a **reference architecture**, not Last Mile Health's internal architecture and not a claim of deployment.

## Principles
1. Offline-first: core field workflows remain usable without connectivity.
2. Interoperability by contract: versioned APIs, terminology governance and conformance tests.
3. Bounded AI: models assist information access; clinical decisions remain under approved protocols and human authority.
4. Data minimization and synthetic-only portfolio data.
5. Resilience: durable sync, idempotency, conflict handling, backup and tested restore.
6. Observability without leaking sensitive data.
7. Modular services and replaceable components.
8. Evidence before claims: tests, model cards, threat models, release notes and operational measures.

## Logical architecture

```mermaid
flowchart TB
  subgraph UX["Frontline and programme experience"]
    AND["Android field app / offline workflows"]
    WEB["Supervisor web console"]
    LMS["Learning platform boundary / OppiaMobile / Moodle"]
  end
  subgraph EDGE["Device boundary"]
    DB["Encrypted local database"]
    OUT["Durable sync outbox"]
    SYNC["Sync engine / retry / idempotency / conflict"]
  end
  subgraph APP["Application platform"]
    API["API gateway and FastAPI services"]
    IAM["Identity / RBAC / consent"]
    AUDIT["Audit events"]
    WF["HEW workflow services"]
  end
  subgraph INT["Interoperability"]
    FHIR["FHIR R4 / HL7 adapters"]
    DHIS["DHIS2 aggregate exchange"]
    ECHIS["eCHIS adapter boundary / simulated"]
    MED["Mediation / routing boundary"]
  end
  subgraph AI["AI and data intelligence"]
    RAG["Grounded knowledge retrieval"]
    MODEL["Model gateway / NLP"]
    EVAL["Evaluation and safety gates"]
    DATA["Data quality and analytics"]
    MLOPS["Model registry / monitoring"]
  end
  subgraph OPS["Platform operations"]
    CICD["CI/CD and release controls"]
    OBS["Logs / metrics / traces"]
    SEC["Secrets / security / threat monitoring"]
    DR["Backup / restore / DR"]
  end
  AND --> DB --> OUT --> SYNC --> API
  WEB --> API
  LMS --> API
  API --> IAM
  API --> AUDIT
  API --> WF
  WF --> FHIR
  WF --> DHIS
  WF --> ECHIS
  FHIR --> MED
  API --> RAG --> MODEL --> EVAL
  API --> DATA --> MLOPS
  CICD --> API
  OBS --> API
  SEC --> API
  DR --> DATA
```

## Component responsibilities and evidence

| Component | Responsibility | Required evidence |
|---|---|---|
| Android field client | HEW task flows, local content, forms and validation | Android build, unit/UI tests, offline tests, device matrix, accessibility review |
| Local persistence | Encrypted local storage and schema migration | Encryption configuration, migration tests, retention behavior |
| Sync engine | Durable outbox, retries, idempotency and conflict handling | Network-loss, duplicate/replay and conflict test report |
| Web console | Supervisor review, aggregate status and administration | RBAC tests, accessibility and audit events |
| API services | Auth, validation, versioned endpoints | OpenAPI contract, API tests, rate limiting and error model |
| Identity/audit | Least privilege and accountability | RBAC matrix, threat model and audit completeness |
| FHIR/HL7 | Profile-aware exchange and mapping | StructureDefinition/profile validation, terminology map and contract tests |
| DHIS2 | Aggregate exchange, metadata mapping and reconciliation | Sandbox test and mapping register |
| eCHIS | Government-approved exchange contract | Simulated contract tests until approved sandbox access |
| AI service | Grounded retrieval, model gateway, citations and abstention | Frozen evaluation set, retrieval metrics, safety tests and expert review |
| Data/ML | Quality-controlled ETL, reproducible analysis and model monitoring | Data dictionary, lineage, leakage checks, model card and subgroup analysis |
| Learning platform | Training content and learning-progress exchange | OppiaMobile/Moodle sandbox, API contract and runbook |
| Operations | CI/CD, observability, security, backup and DR | Pipeline, SLOs, security scan, restore test and release notes |

## Core workflows

### Offline field workflow
1. User authenticates while connected and downloads authorized workflow content.
2. User records a synthetic encounter locally; local validation runs.
3. The event is stored in an encrypted database and durable outbox.
4. On reconnection, the client submits an idempotent event.
5. The server validates identity, schema, duplicate key and business rules.
6. Accepted records receive acknowledgements; conflicts enter a review queue.
7. The client records sync state and retains an auditable history.

### AI-assisted knowledge retrieval
1. User asks a question against an approved knowledge collection.
2. Retrieval returns passages with source IDs and version metadata.
3. Policy checks verify topic scope, role and evidence sufficiency.
4. A model response is permitted only under the configured evaluation and policy gates.
5. Responses include source attribution and limitations; insufficient evidence triggers abstention and an approved human pathway.
6. Evaluation telemetry records quality and safety signals without unnecessary personal data.

**Current Project 35 does not yet implement the complete flow:** it uses local lexical retrieval and synthetic knowledge; Qdrant is provisioned but not connected to the query path; no clinical LLM or CDS model is claimed.

### Interoperability
- FHIR is used for scoped individual-level exchange only where profiles and legal basis permit.
- DHIS2 exchange focuses on approved aggregate indicators and metadata.
- eCHIS remains simulated until authorization, data-sharing agreement, approved specification and sandbox access exist.
- HL7 v2 is only for explicitly scoped legacy exchange; it is not interchangeable with FHIR.
- Mappings require terminology, provenance, versioning, error handling and reconciliation.

## Security and clinical safety
- Threat-model device, API, integration and model boundaries.
- Apply least privilege, short-lived credentials, managed secrets and auditable access.
- Encrypt data in transit and at rest; define device-loss and revocation procedures.
- Separate identity from analytics where possible.
- Use synthetic data in this portfolio.
- Treat AI outputs as non-authoritative; require clinical governance and expert review before any real clinical use.
- Prohibit diagnosis, triage, prescribing and autonomous care decisions in this portfolio.
- Maintain model/version traceability, evaluation records, incident escalation and rollback.

## Non-functional requirements to measure

| Attribute | Test approach |
|---|---|
| Offline availability | Airplane-mode end-to-end workflow |
| Sync integrity | Fault injection, replay and idempotency tests |
| Recoverability | Process kill/network interruption and resume |
| API reliability | Contract and resilience tests |
| Performance | Reproducible p50/p95 latency and throughput under documented load |
| Security | Secret/dependency scans and negative RBAC tests |
| Accessibility | Automated/manual keyboard and screen-reader review |
| AI quality | Retrieval relevance, groundedness, abstention and subgroup analysis |
| Interoperability | FHIR/DHIS2 contract tests and reconciliation |
| Operability | Health/readiness, structured logs, alerts, backup and restore |

Set targets from stakeholder needs and publish measured results; do not invent performance outcomes.

## Architecture decision records
- ADR-001 Android storage/encryption.
- ADR-002 Offline sync and conflict semantics.
- ADR-003 Identity, authorization and device trust.
- ADR-004 FHIR profiles, terminology and API versioning.
- ADR-005 DHIS2 aggregate exchange.
- ADR-006 eCHIS boundary and authorization prerequisites.
- ADR-007 AI model gateway, retrieval and abstention.
- ADR-008 Data governance, retention and privacy.
- ADR-009 Cloud, government data center or hybrid topology.
- ADR-010 Observability, backup, DR and release governance.

## Deployment patterns

Support cloud-hosted, government on-premises and hybrid patterns without assuming one is approved. The topology must be selected with the Ministry, data controller, security stakeholders and implementation partners. This repository has no access to LMH or MoH infrastructure.


## Implemented resilience evidence — Project 51

The current synthetic implementation validates the FHIR resource and rejects sensitive field names before the first durable sync write. It then executes Project 42 sync, Project 48 incident intelligence, Project 49 programme analytics and Project 50 executive evidence consolidation across in-process ASGI HTTP boundaries. Each service call has a bounded timeout. A failed dependency produces an explicit failed or partial-failure response with completed stages, failed stage, correlation ID and retryability.

Stable canonical request fingerprints derive the Project 42 and Project 48 idempotency keys. The demonstrated recovery path retries the identical workflow after a simulated Project 48 outage and confirms that Project 42 returns a replay rather than creating a duplicate record. This is compensating retry behavior at the API boundary, not a distributed transaction or automatic orchestration engine.

CI evidence on 16 December 2026: commit `2f9e628b4b3d59c99c6ee5378d3f476aa1d09ba2` passed 135 repository tests, including 20 Project 51 tests. The non-root Docker build, containerized HTTP workflow, authenticated durable-ledger lookup and hash-chain integrity check passed. New tests cover app-restart persistence, run-ID/request binding, attempt history, authenticated lookup and payload-free journal storage. All tests use synthetic payloads and deterministic fault-injection ASGI apps.

**Still required before production:** distributed workflow orchestration and multi-instance coordination, retry budgets/backoff, circuit breakers, distributed tracing, managed identity/secrets, TLS, externally protected hash anchoring/signatures, off-host retention, database encryption/retention and backup/restore testing, performance testing, and authorized health-system integration. Project 36's Android emulator/device end-to-end test remains pending and is not inferred from Project 51's server-side sync contract tests.
