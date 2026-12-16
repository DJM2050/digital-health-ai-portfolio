"""Strict shape, metadata and aggregate-value validation for mock DHIS2 payloads."""
import re
from .metadata import DATASETS,ORG_UNITS,DATA_ELEMENTS
def validate_payload(payload):
 errors=[]
 if not isinstance(payload,dict): return {"valid":False,"errors":[{"path":"$","code":"EXPECTED_OBJECT"}]}
 ds=payload.get("dataSet"); period=payload.get("period"); ou=payload.get("orgUnit"); values=payload.get("dataValues")
 if ds not in DATASETS: errors.append({"path":"dataSet","code":"UNKNOWN_DATASET"})
 if not isinstance(period,str) or not re.fullmatch(r"\d{6}",period) or not 1<=int(period[4:])<=12:
  errors.append({"path":"period","code":"INVALID_MONTHLY_PERIOD"})
 if ou not in ORG_UNITS: errors.append({"path":"orgUnit","code":"UNKNOWN_ORG_UNIT"})
 if not isinstance(values,list) or not values: errors.append({"path":"dataValues","code":"REQUIRED_NONEMPTY_ARRAY"})
 else:
  seen=set()
  for i,item in enumerate(values):
   path=f"dataValues[{i}]"
   if not isinstance(item,dict): errors.append({"path":path,"code":"EXPECTED_OBJECT"}); continue
   de=item.get("dataElement"); value=item.get("value"); combo=item.get("categoryOptionCombo","default")
   if de not in DATA_ELEMENTS: errors.append({"path":path+".dataElement","code":"UNKNOWN_DATA_ELEMENT"})
   elif ds in DATASETS and DATA_ELEMENTS[de]["dataset"]!=ds: errors.append({"path":path+".dataElement","code":"DATA_ELEMENT_NOT_IN_DATASET"})
   key=(de,combo)
   if key in seen: errors.append({"path":path,"code":"DUPLICATE_DATA_VALUE_KEY"})
   seen.add(key)
   if not isinstance(value,str) or not re.fullmatch(r"\d+",value): errors.append({"path":path+".value","code":"EXPECTED_NONNEGATIVE_INTEGER_STRING"})
   if not isinstance(combo,str) or not combo.strip(): errors.append({"path":path+".categoryOptionCombo","code":"REQUIRED_NONEMPTY_STRING"})
 return {"valid":not errors,"errors":errors,"metadata_version":"demo-2026.1"}
def reconcile(payload,expected):
 validation=validate_payload(payload)
 if not validation["valid"]: return {"valid":False,"validation_errors":validation["errors"],"matched":False,"differences":[]}
 if not isinstance(expected,dict): return {"valid":False,"validation_errors":[{"path":"expected","code":"EXPECTED_OBJECT"}],"matched":False,"differences":[]}
 actual={(v["dataElement"],v.get("categoryOptionCombo","default")):int(v["value"]) for v in payload["dataValues"]}
 differences=[]
 for key,value in expected.items():
  if not isinstance(key,str) or "|" not in key or type(value) is not int:
   return {"valid":False,"validation_errors":[{"path":"expected","code":"EXPECTED_KEY_FORMAT_AND_INTEGER_VALUE"}],"matched":False,"differences":[]}
  de,combo=key.split("|",1); observed=actual.get((de,combo))
  if observed!=value: differences.append({"dataElement":de,"categoryOptionCombo":combo,"expected":value,"actual":observed})
 extra=[{"dataElement":de,"categoryOptionCombo":combo,"actual":value} for (de,combo),value in actual.items() if f"{de}|{combo}" not in expected]
 return {"valid":True,"matched":not differences and not extra,"differences":differences,"unexpected_values":extra,"metadata_version":"demo-2026.1"}
