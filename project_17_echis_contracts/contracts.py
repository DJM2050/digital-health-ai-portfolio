"""Illustrative, locally owned eCHIS-like event contracts; not official schemas."""
from copy import deepcopy
CONTRACTS={
 "1.0.0":{"version":"1.0.0","status":"demo","required":["eventId","eventType","eventDate","facilityCode","payloadVersion"],"optional":["data"],"eventTypes":["household_visit","referral","service_aggregate"],"source":"portfolio-mock-contract"},
 "1.1.0":{"version":"1.1.0","status":"demo","required":["eventId","eventType","eventDate","facilityCode","payloadVersion"],"optional":["data","clientCorrelationId"],"eventTypes":["household_visit","referral","service_aggregate"],"source":"portfolio-mock-contract"},
 "2.0.0":{"version":"2.0.0","status":"demo","required":["eventId","eventType","eventDate","facilityCode","payloadVersion","sourceSystem"],"optional":["data","clientCorrelationId"],"eventTypes":["household_visit","referral","service_aggregate","stock_movement"],"source":"portfolio-mock-contract"}
}
def get_contract(version): return deepcopy(CONTRACTS.get(version)) if version in CONTRACTS else None
def list_contracts(): return [deepcopy(v) for v in CONTRACTS.values()]
def compatibility(source_version,target_version):
 source=get_contract(source_version); target=get_contract(target_version)
 if not source or not target: return {"compatible":False,"classification":"unknown-version","changes":[{"code":"UNKNOWN_CONTRACT_VERSION"}]}
 changes=[]
 for field in source["required"]:
  if field not in target["required"] and field not in target["optional"]: changes.append({"field":field,"change":"removed","breaking":True})
 for field in target["required"]:
  if field not in source["required"] and field not in source["optional"]: changes.append({"field":field,"change":"new_required_field","breaking":True})
 for field in target["optional"]:
  if field not in source["required"] and field not in source["optional"]: changes.append({"field":field,"change":"new_optional_field","breaking":False})
 removed_types=set(source["eventTypes"])-set(target["eventTypes"])
 if removed_types: changes.append({"field":"eventType","change":"event_types_removed","values":sorted(removed_types),"breaking":True})
 added_types=set(target["eventTypes"])-set(source["eventTypes"])
 if added_types: changes.append({"field":"eventType","change":"event_types_added","values":sorted(added_types),"breaking":False})
 breaking=any(x.get("breaking") for x in changes)
 return {"from":source_version,"to":target_version,"compatible":not breaking,"classification":"breaking" if breaking else "backward-compatible","changes":changes}
