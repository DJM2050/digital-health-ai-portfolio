# Project 15 — HL7 v2-to-FHIR Mapping & Reconciliation Lab

**Status:** Implemented narrow synthetic mapping service; repository CI passed (run 49815437089). **Data mode:** synthetic messages only.

## Purpose
Demonstrate a versioned, traceable mapping path from a constrained HL7 v2 ADT/ORU subset into FHIR R4 Patient and Observation resources. The mapper builds on Project 37's narrow HL7 parser and complements Project 14's selected-profile validation.

## Implemented mapping
| HL7 source | FHIR target | Mapping behaviour |
|---|---|---|
| PID-3 | Patient.identifier[0].value | Patient identifier retained as synthetic identifier value |
| PID-3 | Observation.subject.reference | Reference to deterministic generated Patient resource ID |
| OBX-3 | Observation.code | CodeableConcept; `LN` coding system mapped to LOINC URI, otherwise local URI/text |
| OBX-5 + OBX-2 | Observation.valueQuantity / valueString | `NM` to numeric Quantity; `ST`/`TX` to string |
| OBX-6 | Observation.valueQuantity.unit | Unit text copied; no inferred UCUM conversion |
| OBX-11 | Observation.status | Selected F/P/C/X status-code mapping |

Each mapping result includes a source-field-to-target-path provenance list and mapping version. Deterministic resource/reconciliation identifiers support idempotent processing. Unsupported values and malformed messages are quarantined into an error queue; operators can record a resolution disposition.

## Run
```bash
pip install -r requirements.txt
uvicorn project_15_hl7_fhir_mapping.api:app --host 127.0.0.1 --port 8015
python -m pytest -q project_15_hl7_fhir_mapping/tests
```

API routes:
- `POST /v1/reconciliations` — map and record an HL7 message.
- `GET /v1/reconciliations/{id}` — inspect mapping outcome.
- `GET /v1/errors?status=open` — inspect the error queue.
- `POST /v1/errors/{id}/resolve` — record a resolution disposition.

## Scope and limitations
Only synthetic ADT^A01, ADT^A04 and ORU^R01 message types supported by Project 37's parser are accepted. Mapping is intentionally narrow: PID-3 and selected OBX fields only. It does not implement complete HL7 v2 conformance, all OBX datatypes, repetitions, escape sequences, message acknowledgements, terminology validation, UCUM conversion, encounter/visit mapping, FHIR transaction semantics, full round-trip reconstruction, durable queues, distributed idempotency or live system integration.

OBX-3 coding system `LN` is mapped to the LOINC URI, but the code itself is not clinically validated. Other coding systems are retained under a demonstration URI and must not be treated as authoritative. The generated FHIR resources are not guaranteed to conform to a national implementation guide; validate them against an approved profile pack before use.

The in-memory reconciliation ledger is not durable. Error resolution records a human disposition; it does not automatically repair source messages or replay them. The API is synthetic-only and does not authenticate callers. Do not submit real patient data, production messages or credentials.

## Tests
Tests cover ORU observation mapping, ADT patient mapping, field-level provenance, numeric conversion, error quarantine, idempotency, error resolution and strict API schemas.