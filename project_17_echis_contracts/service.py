"""In-memory mock contract gateway with event idempotency and quarantine."""
import hashlib,json
from datetime import datetime,timezone
from .validator import validate_event
class ContractService:
 def __init__(self): self.events={}; self.errors={}
 def ingest(self,payload,version,actor_id):
  result=validate_event(payload,version)
  raw=json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False)
  digest=hashlib.sha256((version+"|"+raw).encode()).hexdigest()
  if result["valid"]:
   event_id=payload["eventId"]
   key=(version,event_id)
   if key in self.events:
    existing=self.events[key]
    return {**existing,"duplicate":True}
   record={"event_id":event_id,"contract_version":version,"payload_hash":digest,"status":"accepted","validation":result,"actor_id":actor_id,"created_at":datetime.now(timezone.utc).isoformat(),"duplicate":False}
   self.events[key]=record; return dict(record)
  eid="q-"+digest[:16]
  record={"error_id":eid,"contract_version":version,"payload_hash":digest,"status":"quarantined","validation":result,"actor_id":actor_id,"created_at":datetime.now(timezone.utc).isoformat()}
  self.errors[eid]=record; return dict(record)
 def list_errors(self): return [dict(x) for x in self.errors.values()]
