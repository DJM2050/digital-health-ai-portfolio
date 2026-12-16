"""Selected profile-aware validation with explicit scope and source provenance."""
from __future__ import annotations
from .profiles import get_profile,list_profiles

class ProfileValidationError(ValueError): pass
def issue(path,code,message): return {"path":path,"code":code,"message":message}
def validate(resource,profile_canonical,version=None):
 errors=[]
 if not isinstance(resource,dict): return {"valid":False,"errors":[issue("$","EXPECTED_OBJECT","FHIR resource must be a JSON object")]}
 profile=get_profile(profile_canonical,version)
 if not profile: return {"valid":False,"errors":[issue("profile","UNKNOWN_PROFILE","Requested profile is not in the pinned local profile pack")],"profile":None}
 if resource.get("resourceType")!=profile["resourceType"]:
  errors.append(issue("resourceType","RESOURCE_TYPE_MISMATCH",f"Profile requires {profile['resourceType']}"))
 meta=resource.get("meta")
 if meta is not None and not isinstance(meta,dict):
  errors.append(issue("meta","EXPECTED_OBJECT","meta must be an object"))
 elif isinstance(meta,dict) and "profile" in meta:
  declared=meta["profile"]
  if not isinstance(declared,list) or any(not isinstance(x,str) for x in declared):
   errors.append(issue("meta.profile","EXPECTED_CANONICAL_ARRAY","meta.profile must be an array of canonical URL strings"))
  elif profile["canonical"] not in declared:
   errors.append(issue("meta.profile","PROFILE_NOT_DECLARED","The selected profile is not declared in meta.profile"))
 rules=profile["rules"]
 for field,rule in rules.items():
  value=resource.get(field)
  if rule=="non_empty_string":
   if not isinstance(value,str) or not value.strip(): errors.append(issue(field,"REQUIRED_NON_EMPTY_STRING",f"{field} must be a non-empty string"))
  elif rule=="non_empty_array":
   if not isinstance(value,list) or not value: errors.append(issue(field,"REQUIRED_NON_EMPTY_ARRAY",f"{field} must be a non-empty array"))
   elif field=="identifier":
    for i,item in enumerate(value):
     if not isinstance(item,dict) or not isinstance(item.get("value"),str) or not item["value"].strip():
      errors.append(issue(f"identifier[{i}].value","REQUIRED_IDENTIFIER_VALUE","Each identifier requires a non-empty value"))
   elif field=="name":
    for i,item in enumerate(value):
     if not isinstance(item,dict) or not any(isinstance(item.get(k),str) and item[k].strip() for k in ("text","family")) and not (isinstance(item,dict) and isinstance(item.get("given"),list) and any(isinstance(v,str) and v.strip() for v in item["given"])):
      errors.append(issue(f"name[{i}]","INVALID_HUMAN_NAME","Each name requires text, family or at least one given name"))
  elif rule=="observation_status":
   allowed={"registered","preliminary","final","amended","corrected","cancelled","entered-in-error","unknown"}
   if value not in allowed: errors.append(issue("status","INVALID_OBSERVATION_STATUS","status must be a valid FHIR R4 Observation.status code"))
  elif rule=="codeable_concept":
   if not isinstance(value,dict): errors.append(issue("code","EXPECTED_CODEABLE_CONCEPT","code must be a CodeableConcept object"))
   else:
    coding=value.get("coding",[])
    has_text=isinstance(value.get("text"),str) and bool(value["text"].strip())
    has_coding=isinstance(coding,list) and any(isinstance(c,dict) and isinstance(c.get("code"),str) and c["code"].strip() for c in coding)
    if not has_text and not has_coding: errors.append(issue("code","CODEABLE_CONCEPT_EMPTY","code requires text or at least one coding with a code"))
  elif rule=="patient_reference":
   if not isinstance(value,dict) or not isinstance(value.get("reference"),str) or not value["reference"].startswith("Patient/") or not value["reference"][8:]:
    errors.append(issue("subject.reference","EXPECTED_PATIENT_REFERENCE","subject.reference must reference Patient/{id}"))
 return {"valid":not errors,"errors":errors,"profile":{"canonical":profile["canonical"],"version":profile["version"],"baseDefinition":profile["baseDefinition"],"fhirVersion":profile["fhirVersion"],"source":profile["source"],"scope":profile["scope"]},"validation_level":"selected-profile-constraints"}
def validate_many(cases):
 results=[]
 for case in cases:
  result=validate(case["resource"],case["profile"],case.get("version"))
  results.append({"case_id":case["case_id"],"expected_valid":case["expected_valid"],"result":result,"expectation_met":result["valid"] is case["expected_valid"]})
 return {"cases":len(results),"passed":sum(x["expectation_met"] for x in results),"failed":sum(not x["expectation_met"] for x in results),"results":results}
