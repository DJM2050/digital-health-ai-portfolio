"""Versioned, provenance-preserving synthetic HL7 v2 to FHIR R4 mapper."""
from __future__ import annotations
import hashlib,re
from decimal import Decimal,InvalidOperation
from project_37_interoperability.validators import parse_hl7v2_message

MAPPING_VERSION="1.0.0"
LOINC="http://loinc.org"
def _id(prefix,value):
 return prefix+"-"+hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]
def _segments(message):
 return [line.strip("\r").split("|") for line in message.strip().splitlines() if line.strip("\r")]
def _provenance(source,path,transform="direct"):
 return {"source_field":source,"target_path":path,"transform":transform,"mapping_version":MAPPING_VERSION}
def map_message(message):
 if not isinstance(message,str) or not message.strip(): raise ValueError("HL7 message is empty")
 parsed=parse_hl7v2_message(message)
 segs=_segments(message); msh=segs[0]
 if len(msh)<=9 or not msh[9].strip(): raise ValueError("MSH-10 message control ID is required")
 control_id=msh[9].strip()
 pid=next((x for x in segs if x[0]=="PID"),None)
 if pid is None or len(pid)<=3 or not pid[3].strip(): raise ValueError("PID-3 patient identifier is required")
 patient_identifier=pid[3].strip()
 patient_id=_id("pat",patient_identifier)
 patient={"resourceType":"Patient","id":patient_id,"identifier":[{"system":"https://portfolio.example.org/identifiers/hl7v2","value":patient_identifier}]}
 resources=[patient]; provenance=[_provenance("PID-3","Patient.identifier[0].value"),_provenance("PID-3","Observation.subject.reference","reference to generated Patient.id")]
 errors=[]
 observations=0
 if parsed["message_type"]=="ORU^R01":
  for index,obx in enumerate(x for x in segs if x[0]=="OBX"):
   if len(obx)<=5:
    errors.append({"segment":"OBX","field":"OBX-5","code":"MISSING_OBSERVATION_VALUE","message":"OBX-5 observation value is required"}); continue
   datatype=obx[2] if len(obx)>2 else ""
   identifier=obx[3] if len(obx)>3 else ""
   value=obx[5]
   parts=identifier.split("^")
   code=parts[0].strip() if parts else ""
   display=parts[1].strip() if len(parts)>1 else ""
   coding_system=parts[2].strip() if len(parts)>2 else ""
   if not code and not display:
    errors.append({"segment":"OBX","field":"OBX-3","code":"MISSING_OBSERVATION_CODE","message":"OBX-3 requires a code or display"}); continue
   coding=[]
   if code:
    system=LOINC if coding_system=="LN" else ("https://portfolio.example.org/codes/"+coding_system if coding_system else None)
    entry={"code":code}
    if system: entry["system"]=system
    if display: entry["display"]=display
    coding.append(entry)
   codeable={"coding":coding} if coding else {}
   if display: codeable["text"]=display
   observation_id=_id("obs",control_id+":"+str(index)+":"+str(identifier))
   observation={"resourceType":"Observation","id":observation_id,"status":{"F":"final","P":"preliminary","C":"corrected","X":"cancelled"}.get(obx[11] if len(obx)>11 else "","registered"),"code":codeable,"subject":{"reference":"Patient/"+patient_id}}
   if datatype=="NM":
    try:
     numeric=Decimal(value)
     if not numeric.is_finite(): raise InvalidOperation()
     observation["valueQuantity"]={"value":float(numeric),"unit":obx[6] if len(obx)>6 and obx[6] else ""}
    except (InvalidOperation,ValueError):
     errors.append({"segment":"OBX","field":"OBX-5","code":"INVALID_NUMERIC_VALUE","message":"OBX-2 NM requires a finite numeric OBX-5 value"}); continue
   elif datatype in {"ST","TX"}:
    observation["valueString"]=value
   else:
    errors.append({"segment":"OBX","field":"OBX-2","code":"UNSUPPORTED_VALUE_TYPE","message":f"OBX value type {datatype or '(empty)'} is outside mapping scope"}); continue
   resources.append(observation); observations+=1
   provenance.extend([
    _provenance("OBX-3","Observation.code.coding[0]","CE/CWE identifier components"),
    _provenance("OBX-5","Observation.value[x]","NM to valueQuantity; ST/TX to valueString"),
    _provenance("OBX-6","Observation.valueQuantity.unit","direct when NM"),
    _provenance("OBX-11","Observation.status","HL7 result status code mapping")
   ])
  if not observations and not errors:
   errors.append({"segment":"OBX","field":"OBX","code":"NO_OBSERVATIONS","message":"ORU^R01 requires at least one supported OBX observation"})
 bundle={"resourceType":"Bundle","type":"collection","identifier":{"system":"https://portfolio.example.org/reconciliation","value":control_id},"entry":[{"resource":{"resourceType":r["resourceType"],**r}} for r in resources]}
 reconciliation_id=_id("rec",control_id+"|"+hashlib.sha256(message.encode()).hexdigest())
 return {"reconciliation_id":reconciliation_id,"message_control_id":control_id,"message_type":parsed["message_type"],"mapping_version":MAPPING_VERSION,"status":"partial" if errors and observations else "rejected" if errors else "mapped","bundle":bundle,"field_provenance":provenance,"mapped_observation_count":observations,"errors":errors,"source_message_sha256":hashlib.sha256(message.encode()).hexdigest()}
