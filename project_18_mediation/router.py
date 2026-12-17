"""Adapter-isolated mediation, bounded retries and dead-letter handling."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, uuid
class MediationError(ValueError): pass
def timestamp(): return datetime.now(timezone.utc).isoformat()
def fingerprint(payload): return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
class MediationGateway:
 def __init__(self):
  self.routes={}; self.adapters={}; self.messages={}; self.idempotency={}; self.dead_letters=[]
 def register_adapter(self,name,handler):
  if not isinstance(name,str) or not name.strip() or not callable(handler): raise MediationError("adapter name and callable handler required")
  if name in self.adapters: raise MediationError("adapter already registered")
  self.adapters[name]=handler
  return {"adapter":name,"registered":True}
 def register_route(self,route_id,adapter,message_types,max_attempts=3):
  if not isinstance(route_id,str) or not route_id.strip(): raise MediationError("route_id required")
  if route_id in self.routes: raise MediationError("route already exists")
  if adapter not in self.adapters: raise MediationError("adapter is not registered")
  if not isinstance(message_types,list) or not message_types or any(not isinstance(x,str) or not x.strip() for x in message_types): raise MediationError("message_types must be a non-empty list")
  if len(set(message_types))!=len(message_types): raise MediationError("duplicate message type")
  if not isinstance(max_attempts,int) or not 1<=max_attempts<=10: raise MediationError("max_attempts must be between 1 and 10")
  self.routes[route_id]={"route_id":route_id,"adapter":adapter,"message_types":sorted(message_types),"max_attempts":max_attempts,"active":True,"created_at":timestamp()}
  return dict(self.routes[route_id])
 def set_route_active(self,route_id,active):
  r=self._route(route_id)
  if not isinstance(active,bool): raise MediationError("active must be boolean")
  r["active"]=active
  return dict(r)
 def dispatch(self,route_id,message_type,payload,source_system,idempotency_key,correlation_id=None):
  r=self._route(route_id)
  if not r["active"]: raise MediationError("route is inactive")
  if message_type not in r["message_types"]: raise MediationError("message type is not allowed on route")
  if not isinstance(payload,dict): raise MediationError("payload must be an object")
  for field,value in (("source_system",source_system),("idempotency_key",idempotency_key)):
   if not isinstance(value,str) or not value.strip() or len(value)>128: raise MediationError(f"{field} required")
  key=(route_id,idempotency_key); digest=fingerprint(payload)
  if key in self.idempotency:
   prior=self.messages[self.idempotency[key]]
   if prior["payload_digest"]!=digest or prior["message_type"]!=message_type:
    raise MediationError("idempotency key reused with different message content")
   return {**self.public_message(prior["message_id"]),"duplicate":True}
  cid=correlation_id or str(uuid.uuid4())
  if not isinstance(cid,str) or not cid.strip() or len(cid)>128: raise MediationError("invalid correlation_id")
  mid=str(uuid.uuid4())
  m={"message_id":mid,"route_id":route_id,"adapter":r["adapter"],"message_type":message_type,"source_system":source_system,"correlation_id":cid,"idempotency_key":idempotency_key,"payload":payload,"payload_digest":digest,"status":"queued","attempts":0,"max_attempts":r["max_attempts"],"created_at":timestamp(),"updated_at":timestamp(),"attempt_history":[],"last_error":None}
  self.messages[mid]=m; self.idempotency[key]=mid
  self._attempt(m)
  return {**self.public_message(mid),"duplicate":False}
 def retry(self,message_id):
  m=self._message(message_id)
  if m["status"] not in {"retryable","dead_lettered"}: raise MediationError("message is not eligible for retry")
  if m["attempts"]>=m["max_attempts"]: raise MediationError("retry limit reached")
  if m["status"]=="dead_lettered":
   self.dead_letters=[x for x in self.dead_letters if x["message_id"]!=message_id]
  m["status"]="queued"; self._attempt(m)
  return self.public_message(message_id)
 def _attempt(self,m):
  m["attempts"]+=1; m["updated_at"]=timestamp()
  try:
   result=self.adapters[m["adapter"]]({"message_id":m["message_id"],"message_type":m["message_type"],"source_system":m["source_system"],"correlation_id":m["correlation_id"],"payload":m["payload"]})
   m["status"]="delivered"; m["last_error"]=None
   m["attempt_history"].append({"attempt":m["attempts"],"status":"delivered","at":timestamp(),"result":result if isinstance(result,dict) else {"result":str(result)}})
  except Exception as exc:
   m["last_error"]=f"{type(exc).__name__}: {str(exc)[:300]}"
   terminal=m["attempts"]>=m["max_attempts"]
   m["status"]="dead_lettered" if terminal else "retryable"
   m["attempt_history"].append({"attempt":m["attempts"],"status":m["status"],"at":timestamp(),"error":m["last_error"]})
   if terminal:
    self.dead_letters.append({"message_id":m["message_id"],"route_id":m["route_id"],"correlation_id":m["correlation_id"],"reason":m["last_error"],"created_at":timestamp()})
  return m
 def public_message(self,message_id):
  m=self._message(message_id)
  return {k:v for k,v in m.items() if k not in {"payload","payload_digest","idempotency_key"}}
 def get_message(self,message_id):
  m=self._message(message_id)
  return {**self.public_message(message_id),"payload":m["payload"],"payload_digest":m["payload_digest"]}
 def list_dead_letters(self):
  return [dict(x) for x in self.dead_letters]
 def _route(self,route_id):
  if route_id not in self.routes: raise MediationError("route not found")
  return self.routes[route_id]
 def _message(self,message_id):
  if message_id not in self.messages: raise MediationError("message not found")
  return self.messages[message_id]
