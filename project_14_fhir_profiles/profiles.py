"""Pinned, explicitly scoped demonstration profile definitions.

Base resource semantics reference HL7 FHIR R4 4.0.1. The two
community profiles are portfolio-owned illustrative profiles, not national
implementation guides or official HL7 profiles.
"""
from copy import deepcopy

FHIR_VERSION="4.0.1"
PROFILES={
 "https://portfolio.example.org/fhir/StructureDefinition/community-patient|1.0.0":{
  "canonical":"https://portfolio.example.org/fhir/StructureDefinition/community-patient",
  "version":"1.0.0","name":"CommunityPatient","resourceType":"Patient",
  "baseDefinition":"http://hl7.org/fhir/StructureDefinition/Patient",
  "fhirVersion":FHIR_VERSION,"kind":"resource","status":"draft",
  "source":"https://hl7.org/fhir/R4/patient.html",
  "scope":"Selected profile constraints: id, identifier and name required; not a complete FHIR validator.",
  "rules":{"id":"non_empty_string","identifier":"non_empty_array","name":"non_empty_array"}
 },
 "https://portfolio.example.org/fhir/StructureDefinition/community-observation|1.0.0":{
  "canonical":"https://portfolio.example.org/fhir/StructureDefinition/community-observation",
  "version":"1.0.0","name":"CommunityObservation","resourceType":"Observation",
  "baseDefinition":"http://hl7.org/fhir/StructureDefinition/Observation",
  "fhirVersion":FHIR_VERSION,"kind":"resource","status":"draft",
  "source":"https://hl7.org/fhir/R4/observation.html",
  "scope":"Selected base and profile constraints: status, code and Patient subject required; not a complete FHIR validator.",
  "rules":{"status":"observation_status","code":"codeable_concept","subject":"patient_reference"}
 }
}
def list_profiles():
 return [deepcopy(v) for v in PROFILES.values()]
def get_profile(canonical,version=None):
 key=f"{canonical}|{version or '1.0.0'}"
 profile=PROFILES.get(key)
 return deepcopy(profile) if profile else None
