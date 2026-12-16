"""Versioned multilingual content approval workflow; synthetic data only."""
from datetime import datetime, timezone
import re
LANGS={"en","am","om"}
class ContentError(ValueError): pass
def now(): return datetime.now(timezone.utc).isoformat()
def required(v,n,limit=4000):
 if not isinstance(v,str) or not v.strip() or len(v)>limit: raise ContentError(f"{n} is required and must be <= {limit} characters")
 return v.strip()
class ContentRegistry:
 def __init__(self):
  self.items={}; self.glossary=[]; self.audit=[]
 def _item(self,cid):
  if cid not in self.items: raise ContentError("content item not found")
  return self.items[cid]
 def _event(self,cid,action,actor,details=None):
  self.audit.append({"content_id":cid,"action":action,"actor_id":actor,"at":now(),"details":details or {}})
 def create(self,content_id,title,source_language,source_text,source_reference,author_id):
  cid=required(content_id,"content_id",128)
  if cid in self.items: raise ContentError("content_id already exists")
  if source_language not in LANGS: raise ContentError("unsupported source language")
  item={"content_id":cid,"title":required(title,"title",256),"source_language":source_language,"source_text":required(source_text,"source_text"),"source_reference":required(source_reference,"source_reference",512),"author_id":required(author_id,"author_id",128),"version":1,"source_status":"draft","source_reviewed_by":None,"translations":{},"published_languages":[],"created_at":now()}
  self.items[cid]=item; self._event(cid,"created",author_id,{"version":1})
  return self.get(cid)
 def submit_source(self,cid,actor_id):
  x=self._item(cid)
  if actor_id!=x["author_id"]: raise ContentError("only the content author may submit source")
  if x["source_status"]!="draft": raise ContentError("source is not in draft")
  x["source_status"]="in_review"; self._event(cid,"source_submitted",actor_id); return self.get(cid)
 def review_source(self,cid,reviewer_id,decision,reviewer_role):
  x=self._item(cid)
  if reviewer_role not in {"content_reviewer","clinical_reviewer"}: raise ContentError("reviewer role is not permitted")
  if reviewer_id==x["author_id"]: raise ContentError("author cannot approve own source")
  if x["source_status"]!="in_review": raise ContentError("source is not awaiting review")
  if decision not in {"approve","reject"}: raise ContentError("decision must be approve or reject")
  x["source_status"]="approved" if decision=="approve" else "rejected"; x["source_reviewed_by"]=reviewer_id
  self._event(cid,"source_"+decision,reviewer_id,{"role":reviewer_role}); return self.get(cid)
 def revise(self,cid,actor_id,source_text,source_reference):
  x=self._item(cid)
  if actor_id!=x["author_id"]: raise ContentError("only author may revise source")
  x["version"]+=1; x["source_text"]=required(source_text,"source_text"); x["source_reference"]=required(source_reference,"source_reference",512)
  x["source_status"]="draft"; x["source_reviewed_by"]=None; x["translations"]={}; x["published_languages"]=[]
  self._event(cid,"source_revised",actor_id,{"version":x["version"]}); return self.get(cid)
 def add_translation(self,cid,language,text,translator_id,glossary_version=None):
  x=self._item(cid)
  if x["source_status"]!="approved": raise ContentError("source must be approved before translation")
  if language not in LANGS or language==x["source_language"]: raise ContentError("unsupported target language")
  if language in x["translations"]: raise ContentError("translation already exists; revise source to create a new version")
  x["translations"][language]={"language":language,"text":required(text,"translation_text"),"translator_id":required(translator_id,"translator_id",128),"glossary_version":glossary_version,"status":"draft","reviewed_by":None,"review_notes":None}
  self._event(cid,"translation_created",translator_id,{"language":language}); return self.get(cid)
 def submit_translation(self,cid,language,actor_id):
  x=self._item(cid); t=self._translation(x,language)
  if actor_id!=t["translator_id"]: raise ContentError("only translator may submit translation")
  if t["status"]!="draft": raise ContentError("translation is not in draft")
  t["status"]="in_review"; self._event(cid,"translation_submitted",actor_id,{"language":language}); return self.get(cid)
 def review_translation(self,cid,language,reviewer_id,decision,reviewer_role,notes=""):
  x=self._item(cid); t=self._translation(x,language)
  if reviewer_role not in {"language_reviewer","clinical_reviewer"}: raise ContentError("reviewer role is not permitted")
  if reviewer_id==t["translator_id"]: raise ContentError("translator cannot approve own translation")
  if t["status"]!="in_review": raise ContentError("translation is not awaiting review")
  if decision not in {"approve","reject"}: raise ContentError("decision must be approve or reject")
  t["status"]="approved" if decision=="approve" else "rejected"; t["reviewed_by"]=reviewer_id; t["review_notes"]=required(notes,"review_notes",1000) if notes else ""
  self._event(cid,"translation_"+decision,reviewer_id,{"language":language,"role":reviewer_role}); return self.get(cid)
 def publish(self,cid,actor_id,languages):
  x=self._item(cid)
  if actor_id!=x["author_id"]: raise ContentError("only content owner may publish")
  if x["source_status"]!="approved": raise ContentError("source must be approved")
  if not isinstance(languages,list) or not languages: raise ContentError("at least one approved language is required")
  if len(set(languages))!=len(languages): raise ContentError("duplicate language")
  for lang in languages:
   if lang==x["source_language"]:
    continue
   t=self._translation(x,lang)
   if t["status"]!="approved": raise ContentError(f"translation {lang} is not approved")
  x["published_languages"]=sorted(languages); self._event(cid,"published",actor_id,{"languages":sorted(languages),"version":x["version"]})
  return self.get(cid)
 def add_glossary_term(self,term,language,preferred,source,owner_id):
  if language not in LANGS: raise ContentError("unsupported language")
  entry={"term":required(term,"term",256),"language":language,"preferred_translation":required(preferred,"preferred_translation",256),"source_reference":required(source,"source_reference",512),"owner_id":required(owner_id,"owner_id",128),"version":len(self.glossary)+1,"created_at":now()}
  if any(g["term"].casefold()==entry["term"].casefold() and g["language"]==language for g in self.glossary): raise ContentError("glossary term already exists for language")
  self.glossary.append(entry); return entry
 def _translation(self,x,lang):
  if lang not in x["translations"]: raise ContentError("translation not found")
  return x["translations"][lang]
 def get(self,cid):
  x=self._item(cid)
  return {**x,"translations":{k:dict(v) for k,v in x["translations"].items()}}
 def audit_for(self,cid): self._item(cid); return [dict(e) for e in self.audit if e["content_id"]==cid]
