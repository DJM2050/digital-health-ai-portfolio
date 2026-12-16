"""Strict validation against an explicitly selected mock contract version."""
from datetime import date
from .contracts import get_contract
def validate_event(payload,version):
 contract=get_contract(version)
 if contract is None:return {"valid":False,"contract_version":version,"errors":[{"path":"contract_version","code":"UNKNOWN_VERSION"}]}
 errors=[]
 if not isinstance(payload,dict):return {"valid":False,"contract_version":version,"errors":[{"path":"$","code":"EXPECTED_OBJECT"}]}
 allowed=set(contract["required"]+contract["optional"])
 for field in contract["required"]:
  if field not in payload or payload[field] is None or payload[field]=="":
   errors.append({"path":field,"code":"REQUIRED_FIELD"})
 for field in payload:
  if field not in allowed: errors.append({"path":field,"code":"UNDECLARED_FIELD"})
 for field in ("eventId","facilityCode","payloadVersion"):
  if field in payload and (not isinstance(payload[field],str) or not payload[field].strip()):
   errors.append({"path":field,"code":"EXPECTED_NONEMPTY_STRING"})
 if payload.get("payloadVersion")!=version: errors.append({"path":"payloadVersion","code":"VERSION_MISMATCH"})
 if payload.get("eventType") not in contract["eventTypes"]: errors.append({"path":"eventType","code":"UNSUPPORTED_EVENT_TYPE"})
 if "eventDate" in payload:
  try: date.fromisoformat(payload["eventDate"])
  except (ValueError,TypeError): errors.append({"path":"eventDate","code":"INVALID_ISO_DATE"})
 if "data" in payload and not isinstance(payload["data"],dict): errors.append({"path":"data","code":"EXPECTED_OBJECT"})
 if "clientCorrelationId" in payload and not isinstance(payload["clientCorrelationId"],str): errors.append({"path":"clientCorrelationId","code":"EXPECTED_STRING"})
 if "sourceSystem" in payload and not isinstance(payload["sourceSystem"],str): errors.append({"path":"sourceSystem","code":"EXPECTED_STRING"})
 return {"valid":not errors,"contract_version":version,"contract_source":contract["source"],"errors":errors}
