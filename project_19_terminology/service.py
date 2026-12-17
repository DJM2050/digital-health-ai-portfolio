"""Versioned local terminology map with exact, ambiguous and unmapped outcomes."""
from datetime import datetime,timezone
import uuid
class TerminologyError(ValueError): pass
def now(): return datetime.now(timezone.utc).isoformat()
def norm(value):
 return " ".join(value.casefold().strip().split()) if isinstance(value,str) else ""
class TerminologyService:
 def __init__(self):
  self.mappings=[]; self.review_queue=[]; self.version=1
  self.add_mapping("SYN-ECHIS","ANC1","Antenatal first contact","SYN-INDICATOR","ANC_FIRST_CONTACT","Antenatal first contact","demo-terminology-2026.1","seed-owner")
  self.add_mapping("SYN-DHIS2","ANC1","Antenatal first contact","SYN-INDICATOR","ANC_FIRST_CONTACT","Antenatal first contact","demo-terminology-2026.1","seed-owner")
  self.add_mapping("SYN-ECHIS","PNC1","Postnatal first contact","SYN-INDICATOR","PNC_FIRST_CONTACT","Postnatal first contact","demo-terminology-2026.1","seed-owner")
 def add_mapping(self,source_system,source_code,source_display,target_system,target_code,target_display,source_reference,approved_by):
  fields=[("source_system",source_system),("source_code",source_code),("source_display",source_display),("target_system",target_system),("target_code",target_code),("target_display",target_display),("source_reference",source_reference),("approved_by",approved_by)]
  for n,v in fields:
   if not isinstance(v,str) or not v.strip() or len(v)>256: raise TerminologyError(f"{n} is required")
  key=(source_system,source_code)
  if any((m["source_system"],m["source_code"])==key and m["status"]=="active" for m in self.mappings): raise TerminologyError("active mapping already exists for source code")
  self.version+=1
  item={"mapping_id":str(uuid.uuid4()),"source_system":source_system,"source_code":source_code,"source_display":source_display,"target_system":target_system,"target_code":target_code,"target_display":target_display,"source_reference":source_reference,"approved_by":approved_by,"map_version":self.version,"status":"active","created_at":now()}
  self.mappings.append(item); return dict(item)
 def resolve(self,source_system,source_code,source_display=None,create_review=True):
  if not source_system or not source_code: raise TerminologyError("source_system and source_code are required")
  exact=[m for m in self.mappings if m["status"]=="active" and m["source_system"]==source_system and m["source_code"]==source_code]
  if len(exact)==1: return {"outcome":"exact","match_method":"source_system_and_code","mapping":dict(exact[0]),"candidates":[]}
  if len(exact)>1: return self._ambiguous(source_system,source_code,source_display,exact,create_review)
  display=norm(source_display)
  candidates=[m for m in self.mappings if m["status"]=="active" and display and norm(m["source_display"])==display]
  if len(candidates)==1:
   return {"outcome":"exact","match_method":"normalized_display_fallback","mapping":dict(candidates[0]),"candidates":[]}
  if len(candidates)>1: return self._ambiguous(source_system,source_code,source_display,candidates,create_review)
  queue_id=None
  if create_review:
   existing=next((q for q in self.review_queue if q["source_system"]==source_system and q["source_code"]==source_code and q["status"]=="open"),None)
   if existing: queue_id=existing["queue_id"]
   else:
    queue_id=str(uuid.uuid4()); self.review_queue.append({"queue_id":queue_id,"source_system":source_system,"source_code":source_code,"source_display":source_display or "","status":"open","created_at":now(),"resolved_by":None,"mapping_id":None})
  return {"outcome":"unmapped","match_method":None,"mapping":None,"candidates":[],"review_queue_id":queue_id}
 def _ambiguous(self,source_system,source_code,source_display,candidates,create_review):
  queue_id=None
  if create_review:
   existing=next((q for q in self.review_queue if q["source_system"]==source_system and q["source_code"]==source_code and q["status"]=="open"),None)
   if existing: queue_id=existing["queue_id"]
   else:
    queue_id=str(uuid.uuid4()); self.review_queue.append({"queue_id":queue_id,"source_system":source_system,"source_code":source_code,"source_display":source_display or "","status":"open","created_at":now(),"resolved_by":None,"mapping_id":None})
  return {"outcome":"ambiguous","match_method":"normalized_display_fallback","mapping":None,"candidates":[dict(x) for x in candidates],"review_queue_id":queue_id}
 def resolve_review(self,queue_id,target_system,target_code,target_display,source_reference,reviewer_id):
  q=next((x for x in self.review_queue if x["queue_id"]==queue_id),None)
  if q is None: raise TerminologyError("review item not found")
  if q["status"]!="open": raise TerminologyError("review item is not open")
  mapping=self.add_mapping(q["source_system"],q["source_code"],q["source_display"] or q["source_code"],target_system,target_code,target_display,source_reference,reviewer_id)
  q["status"]="mapped"; q["resolved_by"]=reviewer_id; q["mapping_id"]=mapping["mapping_id"]; q["resolved_at"]=now()
  return {"queue_item":dict(q),"mapping":mapping}
 def list_mappings(self):
  return {"map_version":self.version,"mappings":[dict(x) for x in self.mappings if x["status"]=="active"]}
 def list_review_queue(self,status="open"):
  if status not in {"open","mapped","all"}: raise TerminologyError("status must be open, mapped or all")
  return [dict(x) for x in self.review_queue if status=="all" or x["status"]==status]
