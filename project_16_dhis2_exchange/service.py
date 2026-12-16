"""In-memory, idempotent mock import/export ledger."""
import hashlib,json
from datetime import datetime,timezone
from .validator import validate_payload
def now(): return datetime.now(timezone.utc).isoformat()
class ExchangeService:
 def __init__(self): self.records={}; self.by_hash={}
 def import_payload(self,payload,actor_id):
  canonical=json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False)
  digest=hashlib.sha256(canonical.encode()).hexdigest()
  if digest in self.by_hash:
   record=self.records[self.by_hash[digest]]
   return {**record,"duplicate":True}
  result=validate_payload(payload)
  rid="imp-"+digest[:16]
  record={"import_id":rid,"payload_hash":digest,"status":"accepted" if result["valid"] else "rejected","validation":result,"actor_id":actor_id,"created_at":now(),"duplicate":False,"normalized_payload":payload if result["valid"] else None}
  self.records[rid]=record; self.by_hash[digest]=rid
  return dict(record)
 def export_payload(self,import_id):
  if import_id not in self.records: raise ValueError("import not found")
  r=self.records[import_id]
  if r["status"]!="accepted": raise ValueError("rejected payload cannot be exported")
  return {"metadata_version":"demo-2026.1","payload":r["normalized_payload"],"source_import_id":import_id}
 def get(self,import_id):
  if import_id not in self.records: raise ValueError("import not found")
  return dict(self.records[import_id])
