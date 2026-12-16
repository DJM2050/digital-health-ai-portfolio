"""Immutable, approved, effective-dated content release registry.

This service governs release metadata, not clinical correctness or treatment guidance.
"""
from datetime import datetime,timezone
import hashlib,json
class ReleaseError(ValueError): pass
def parse_dt(value):
 try: dt=datetime.fromisoformat(value.replace("Z","+00:00"))
 except Exception as exc: raise ReleaseError("effective date must be ISO-8601") from exc
 if dt.tzinfo is None: raise ReleaseError("effective date must include timezone")
 return dt.astimezone(timezone.utc)
def required(v,name,limit=4000):
 if not isinstance(v,str) or not v.strip() or len(v)>limit: raise ReleaseError(f"{name} is required")
 return v.strip()
class ClinicalContentRegistry:
 def __init__(self):
  self.releases={}; self.events=[]; self.active_overrides={}
 def _event(self,rid,action,actor,details=None):
  self.events.append({"release_id":rid,"action":action,"actor_id":actor,"at":datetime.now(timezone.utc).isoformat(),"details":details or {}})
 def _get(self,rid):
  if rid not in self.releases: raise ReleaseError("release not found")
  return self.releases[rid]
 def create(self,release_id,content_id,content_version,language,title,body,source_reference,author_id,effective_from,effective_until=None):
  rid=required(release_id,"release_id",128)
  if rid in self.releases: raise ReleaseError("release_id already exists")
  if not isinstance(content_version,int) or content_version<1: raise ReleaseError("content_version must be a positive integer")
  if language not in {"en","am","om"}: raise ReleaseError("unsupported language")
  start=parse_dt(effective_from); end=parse_dt(effective_until) if effective_until else None
  if end and end<=start: raise ReleaseError("effective_until must be after effective_from")
  payload={"content_id":required(content_id,"content_id",128),"content_version":content_version,"language":language,"title":required(title,"title",256),"body":required(body,"body"),"source_reference":required(source_reference,"source_reference",512),"author_id":required(author_id,"author_id",128),"effective_from":start.isoformat(),"effective_until":end.isoformat() if end else None}
  digest=hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
  self.releases[rid]={**payload,"release_id":rid,"content_hash":digest,"status":"draft","reviewed_by":None,"approval_reference":None,"created_at":datetime.now(timezone.utc).isoformat()}
  self._event(rid,"created",author_id,{"content_hash":digest})
  return self.get(rid)
 def submit(self,rid,actor_id):
  r=self._get(rid)
  if actor_id!=r["author_id"]: raise ReleaseError("only author may submit release")
  if r["status"]!="draft": raise ReleaseError("release is not draft")
  r["status"]="in_review"; self._event(rid,"submitted",actor_id); return self.get(rid)
 def review(self,rid,reviewer_id,decision,role,approval_reference):
  r=self._get(rid)
  if role not in {"clinical_content_owner","content_governance_reviewer"}: raise ReleaseError("reviewer role not permitted")
  if reviewer_id==r["author_id"]: raise ReleaseError("author cannot approve own release")
  if r["status"]!="in_review": raise ReleaseError("release is not awaiting review")
  if decision not in {"approve","reject"}: raise ReleaseError("decision must be approve or reject")
  r["status"]="approved" if decision=="approve" else "rejected"
  r["reviewed_by"]=reviewer_id if decision=="approve" else None
  r["approval_reference"]=required(approval_reference,"approval_reference",512) if decision=="approve" else None
  self._event(rid,decision,reviewer_id,{"role":role,"approval_reference":r["approval_reference"]})
  return self.get(rid)
 def retire(self,rid,actor_id,reason):
  r=self._get(rid)
  if r["status"] not in {"approved","scheduled","active"}: raise ReleaseError("release cannot be retired from current state")
  r["status"]="retired"; r["retired_reason"]=required(reason,"reason",512)
  for key,value in list(self.active_overrides.items()):
   if value==rid: del self.active_overrides[key]
  self._event(rid,"retired",actor_id,{"reason":reason}); return self.get(rid)
 def get_current(self,content_id,language,at=None):
  if language not in {"en","am","om"}: raise ReleaseError("unsupported language")
  moment=parse_dt(at) if at else datetime.now(timezone.utc)
  key=(content_id,language)
  if key in self.active_overrides:
   r=self._get(self.active_overrides[key])
   if r["status"]=="active": return self.get(r["release_id"])
  candidates=[]
  for r in self.releases.values():
   if r["content_id"]!=content_id or r["language"]!=language or r["status"] not in {"approved","active","scheduled"}: continue
   start=parse_dt(r["effective_from"]); end=parse_dt(r["effective_until"]) if r["effective_until"] else None
   if start<=moment and (end is None or moment<end): candidates.append(r)
  if not candidates: raise ReleaseError("no effective approved release")
  chosen=max(candidates,key=lambda x:(parse_dt(x["effective_from"]),x["content_version"]))
  if chosen["status"]=="scheduled":
   chosen["status"]="active"; self._event(chosen["release_id"],"activated_by_effective_date","effective-date-scheduler")
  return self.get(chosen["release_id"])
 def activate(self,rid,actor_id,at=None):
  r=self._get(rid); moment=parse_dt(at) if at else datetime.now(timezone.utc)
  if r["status"]!="approved": raise ReleaseError("only approved release can be activated")
  start=parse_dt(r["effective_from"]); end=parse_dt(r["effective_until"]) if r["effective_until"] else None
  if moment<start: r["status"]="scheduled"; self._event(rid,"scheduled",actor_id); return self.get(rid)
  if end and moment>=end: raise ReleaseError("release effective window has ended")
  r["status"]="active"; self._event(rid,"activated",actor_id); return self.get(rid)
 def rollback(self,content_id,language,target_release_id,actor_id,reason):
  target=self._get(target_release_id)
  if target["content_id"]!=content_id or target["language"]!=language: raise ReleaseError("rollback target does not match content and language")
  if target["status"] not in {"approved","active","retired"} or not target["reviewed_by"] or not target["approval_reference"]: raise ReleaseError("rollback target must have prior approval")
  required(reason,"rollback reason",512)
  for r in self.releases.values():
   if r["content_id"]==content_id and r["language"]==language and r["status"]=="active": r["status"]="retired"
  target["status"]="active"
  self.active_overrides[(content_id,language)]=target_release_id
  self._event(target_release_id,"rollback_activated",actor_id,{"reason":reason,"content_id":content_id,"language":language})
  return self.get(target_release_id)
 def get(self,rid):
  r=self._get(rid); return dict(r)
 def audit(self,rid):
  self._get(rid); return [dict(e) for e in self.events if e["release_id"]==rid]
