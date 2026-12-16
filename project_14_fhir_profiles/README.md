# Project 14 — FHIR R4 Profile Validation Lab

**Status:** Implemented selected-profile validation lab; repository CI passed (run 49814824805). **Data mode:** synthetic fixtures only.

## Purpose
Extend Project 37's lightweight FHIR resource-shape checks with an explicit, versioned local profile pack, profile selection, selected cardinality/type/code/reference checks, positive and negative fixtures, and a reproducible validation report.

## Profile pack
| Local canonical | Base definition | Selected constraints |
|---|---|---|
| `https://portfolio.example.org/fhir/StructureDefinition/community-patient` | FHIR R4 Patient | `id`, `identifier` and `name` required; identifier values and HumanName content checked |
| `https://portfolio.example.org/fhir/StructureDefinition/community-observation` | FHIR R4 Observation | valid `status`, non-empty `code` CodeableConcept and `subject.reference` to Patient required |

The profile manifest pins FHIR release 4.0.1, profile versions, base-definition canonicals and HL7 R4 resource documentation references. The local `community-*` canonicals are illustrative portfolio-owned profiles, not official HL7 or Ethiopia implementation-guide profiles.

## Run
```bash
pip install -r requirements.txt
uvicorn project_14_fhir_profiles.api:app --host 127.0.0.1 --port 8014
python -m project_14_fhir_profiles.benchmark
python -m pytest -q project_14_fhir_profiles/tests
```

API:
- `GET /health/live` — scope and FHIR release metadata.
- `GET /v1/profiles` — pinned local profile registry.
- `POST /v1/validate` — validate a resource against an explicit canonical profile and optional version.

## Validation behaviour
The validator fails closed for unknown profiles, resource-type mismatches, incompatible `meta.profile` declarations and violations of the selected profile constraints. Issues include element paths and machine-readable codes. The benchmark contains eight positive/negative synthetic fixtures and writes `output/validation-report.json`.

## Conformance boundary
This is not the official HL7 FHIR validator and does not parse or validate complete StructureDefinition snapshots. It does not implement full cardinality/type evaluation, slicing, terminology bindings, invariants, extensions, choice-type completeness, contained-resource rules, reference resolution, package dependency management or national implementation-guide constraints. HL7 resource documentation is cited as base-definition provenance; local profile rules are intentionally narrow and explicitly enumerated.

Project 37 remains the interoperability sandbox for the broader synthetic FHIR/HL7/DHIS2/eCHIS demonstrations. Project 14 is the focused profile selection and constraint-validation workbench. It does not connect to DHIS2, eCHIS, OpenHIM or any production FHIR server.

## Tests
Tests cover all fixture expectations, profile registry provenance, unknown-profile rejection, Patient identifier/name constraints, Observation status/code/subject constraints, `meta.profile` mismatch and strict API schemas.