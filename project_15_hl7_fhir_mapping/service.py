"""In-memory idempotent reconciliation ledger and error queue."""
from __future__ import annotations
import hashlib
from datetime import datetime,timezone
from .mapper import map_message
class ReconciliationError(ValueError): pass
def now(): return datetime.now(timezone.utc).isoformat()
class ReconciliationService:
 def __init__(self):
  self.records={}; self.by_hash={}; self.errors={}
 def process(self,message,actor_id):
  if not isinstance(message,str) or not message.strip(): raise ReconciliationError("message is required")
  digest=hashlib.sha256(message.encode()).hexdigest()
  if digest in self.by_hash:
   record=self.records[self.by_hash[digest]]
   return {**record,"duplicate":True}
  try:
   result=map_message(message)
  except ValueError as exc:
   rid="rec-"+digest[:16]
   result={"reconciliation_id":rid,"message_control_id":None,"message_type":None,"mapping_version":"1.0.0","status":"rejected","bundle":None,"field_provenance":[],"mapped_observation_count":0,"errors":[{"segment":"MESSAGE","field":"$","code":"INVALID_HL7_MESSAGE","message":str(exc)}],"source_message_sha256":digest}
  result["submitted_by"]=actor_id; result["created_at"]=now(); result["duplicate"]=False
  self.records[result["reconciliation_id"]]=result; self.by_hash[digest]=result["reconciliation_id"]
  if result["errors"]:
   eid="err-"+hashlib.sha256((result["reconciliation_id"]+"|"+str(len(self.errors))).encode()).hexdigest()[:16]
   self.errors[eid]={"error_id":eid,"reconciliation_id":result["reconciliation_id"],"status":"open","errors":result["errors"],"created_at":now(),"resolved_by":None,"resolution_note":None}
   result["error_id"]=eid
  return dict(result)
 def get(self,rid):
  if rid not in self.records: raise ReconciliationError("reconciliation not found")
  return dict(self.records[rid])
 def list_errors(self,status=None):
  return [dict(e) for e in self.errors.values() if status is None or e["status"]==status]
 def resolve_error(self,eid,actor_id,resolution_note):
  if eid not in self.errors: raise ReconciliationError("error not found")
  e=self.errors[eid]
  if e["status"]!="open": raise ReconciliationError("error is not open")
  if not isinstance(resolution_note,str) or not resolution_note.strip(): raise ReconciliationError("resolution_note is required")
  e["status"]="resolved"; e["resolved_by"]=actor_id; e["resolution_note"]=resolution_note.strip(); e["resolved_at"]=now()
  return dict(e)
