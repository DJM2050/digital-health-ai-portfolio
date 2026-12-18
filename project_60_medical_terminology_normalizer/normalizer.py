"""Unicode-safe, exact-match terminology normalization with ambiguity handling."""
from __future__ import annotations
import unicodedata
from collections import defaultdict

def normalize_surface(value:str)->str:
    return " ".join(unicodedata.normalize("NFC",value).strip().split()).casefold()

class TerminologyNormalizer:
    def __init__(self,entries:list[dict]|None=None):
        self._aliases=defaultdict(dict)
        for entry in entries or []:
            if entry.get("approval_status")!="approved":continue
            self._aliases[normalize_surface(entry["alias"])][entry["concept_id"]]=entry
    def resolve(self,surface:str)->dict:
        key=normalize_surface(surface)
        if not key:return {"status":"unmapped","reason":"empty_surface","concept_ids":[]}
        matches=self._aliases.get(key,{})
        ids=sorted(matches)
        if len(ids)==1:
            entry=matches[ids[0]]
            return {"status":"exact","concept_id":ids[0],"display":entry["display"],
              "mapping_version":entry["mapping_version"],"provenance":entry["source_reference"]}
        if len(ids)>1:return {"status":"ambiguous","concept_ids":ids,"human_review_required":True}
        return {"status":"unmapped","concept_ids":[],"human_review_required":True}
    def add_reviewed_alias(self,alias:str,concept_id:str,display:str,reviewer_id:str,
                           source_reference:str,mapping_version:str,approved:bool=False)->dict:
        if not all(x.strip() for x in (alias,concept_id,display,reviewer_id,source_reference,mapping_version)):
            raise ValueError("alias, concept, reviewer, provenance and version are required")
        if not approved:return {"status":"pending_review","stored":False}
        key=normalize_surface(alias)
        self._aliases[key][concept_id]={"alias":alias,"concept_id":concept_id,"display":display,
          "reviewer_id":reviewer_id,"source_reference":source_reference,"mapping_version":mapping_version,
          "approval_status":"approved"}
        return {"status":"approved","stored":True}
