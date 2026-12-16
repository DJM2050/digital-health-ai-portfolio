# Project 37 — Ethiopia Digital Health Interoperability Sandbox

**Status:** Initial synthetic-data reference implementation. Not connected to MoH, EPHI, DHIS2, eCHIS or OpenHIM production environments.

## Purpose
Demonstrate a small, testable interoperability boundary for common digital-health exchange patterns:
- Lightweight FHIR R4 resource-shape checks for synthetic Patient and Observation resources.
- HL7 v2 pipe-delimited message parsing for a deliberately narrow ADT/ORU demonstration.
- DHIS2-style aggregate data-value payload validation.
- An explicitly simulated eCHIS payload contract.
- An exact-match local-code-to-LOINC demonstration crosswalk; unknown codes remain unmapped.
- Traceable validation errors and safe handling of unsupported inputs.

## Run
From the repository root:
```bash
uvicorn project_37_interoperability.main:app --reload --port 8001
python -m pytest project-37-interoperability/tests -q
```
API docs: `/docs`.

## API
- `POST /v1/fhir/validate`
- `POST /v1/hl7v2/parse`
- `POST /v1/dhis2/validate`
- `POST /v1/echis/validate`
- `POST /v1/terminology/map` (example body: `{"local_code":"SYNTH-SBP"}`)

## Important conformance boundary
The FHIR checks are intentionally lightweight structural checks, not validation against the official HL7 FHIR R4 StructureDefinitions or Ethiopia implementation guides. The terminology crosswalk contains only four explicit demonstration mappings; it is not a complete LOINC catalogue, national value set, or clinically approved terminology service. HL7 parsing covers only a narrow synthetic message subset. DHIS2 validation checks payload shape only; it does not authenticate to or exchange data with a DHIS2 instance. The eCHIS endpoint validates a locally defined mock contract only. No OpenHIM gateway is deployed.

## Safety and privacy
Synthetic fixtures only. Do not submit patient data, credentials or confidential health information. This is an engineering demonstration, not a clinical system. Real integration requires data-controller authorization, approved specifications, clinically governed terminology mapping, security review, operational ownership and conformance testing. Every demonstration mapping must be reviewed by qualified local clinical and terminology stakeholders before reuse.
