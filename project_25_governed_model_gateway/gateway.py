"""Fail-closed policy gateway with deterministic local mock only; no external provider calls."""
import hashlib,time
from collections import defaultdict,deque
class GatewayError(ValueError): pass
class GovernedGateway:
 def __init__(self,token,allowed_roles=("reviewer","engineer"),requests_per_minute=30):
  self.token=token;self.allowed_roles=set(allowed_roles);self.limit=requests_per_minute;self.window_seconds=60;self.requests=defaultdict(deque);self.events=[]
 def route(self,prompt,task,actor,credential):
  if not self.token or credential!=self.token: raise PermissionError("valid gateway credential required")
  if actor.get("role") not in self.allowed_roles: raise PermissionError("actor role is not permitted")
  if task not in {"health_knowledge_retrieval","synthetic_document_summary","evaluation"}: raise GatewayError("task is not allowlisted")
  if not isinstance(prompt,str) or not prompt.strip() or len(prompt)>8000: raise GatewayError("prompt is empty or exceeds 8000 characters")
  if any(k in prompt.lower() for k in ("diagnose me","what dose should i take","prescribe medication")): raise GatewayError("clinical advice request blocked")
  bucket=actor.get("request_bucket","anonymous")
  now=time.monotonic(); window=self.requests[bucket]
  while window and now-window[0]>=self.window_seconds: window.popleft()
  if len(window)>=self.limit: raise RuntimeError("rate limit exceeded")
  window.append(now)
  digest=hashlib.sha256(prompt.encode()).hexdigest()
  event={"task":task,"actor_id_hash":hashlib.sha256(str(actor.get("actor_id","")).encode()).hexdigest(),"prompt_sha256":digest,"prompt_version":"p25-policy-1.0","provider":"local_deterministic_mock","decision":"allow"}
  self.events.append(event)
  return {"response":"DEMO ONLY: request accepted by the local deterministic gateway stub; no model inference was performed.","provider":event["provider"],"policy_version":"p25-policy-1.0","prompt_sha256":digest}
