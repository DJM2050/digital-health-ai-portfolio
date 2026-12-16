from fastapi.testclient import TestClient
from project_14_fhir_profiles.api import create_app
from project_14_fhir_profiles.fixtures import CASES,PATIENT_PROFILE,OBSERVATION_PROFILE
from project_14_fhir_profiles.validator import validate,validate_many
def test_all_positive_and_negative_fixtures_match_expected_outcomes():
 result=validate_many(CASES)
 assert result["cases"]==8 and result["passed"]==8 and result["failed"]==0
def test_profile_registry_exposes_fhir_release_and_provenance():
 c=TestClient(create_app()); profiles=c.get("/v1/profiles").json()
 assert len(profiles)==2
 assert all(p["fhirVersion"]=="4.0.1" and p["source"].startswith("https://hl7.org/fhir/R4/") for p in profiles)
def test_unknown_profile_fails_closed():
 result=validate({"resourceType":"Patient"},"https://unknown.example/profile")
 assert not result["valid"] and result["errors"][0]["code"]=="UNKNOWN_PROFILE"
def test_patient_identifier_and_human_name_constraints():
 valid={"resourceType":"Patient","id":"p1","identifier":[{"value":"SYNTH-1"}],"name":[{"given":["Test"]}]}
 assert validate(valid,PATIENT_PROFILE)["valid"]
 valid["identifier"]=[]
 result=validate(valid,PATIENT_PROFILE)
 assert not result["valid"] and any(x["path"]=="identifier" for x in result["errors"])
def test_observation_requires_valid_status_code_concept_and_patient_reference():
 resource={"resourceType":"Observation","status":"final","code":{"text":"synthetic"},"subject":{"reference":"Patient/p1"}}
 assert validate(resource,OBSERVATION_PROFILE)["valid"]
 resource["subject"]={"reference":"Practitioner/p1"}
 result=validate(resource,OBSERVATION_PROFILE)
 assert not result["valid"] and any(x["path"]=="subject.reference" for x in result["errors"])
def test_meta_profile_conflict_is_reported():
 resource={"resourceType":"Patient","id":"p1","identifier":[{"value":"S1"}],"name":[{"text":"Test"}],"meta":{"profile":["https://other.example/profile"]}}
 result=validate(resource,PATIENT_PROFILE)
 assert not result["valid"] and any(x["code"]=="PROFILE_NOT_DECLARED" for x in result["errors"])
def test_api_strict_schema_and_validation_endpoint():
 c=TestClient(create_app())
 assert c.get("/health/live").json()["fhir_release"]=="4.0.1"
 bad=c.post("/v1/validate",json={"profile":PATIENT_PROFILE,"resource":{"resourceType":"Patient"},"extra":True})
 assert bad.status_code==422
 good=c.post("/v1/validate",json={"profile":PATIENT_PROFILE,"resource":{"resourceType":"Patient","id":"p1","identifier":[{"value":"SYNTH-1"}],"name":[{"text":"Synthetic"}]}})
 assert good.status_code==200 and good.json()["valid"]
