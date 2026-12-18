"""Deterministic safety routing baseline; not a clinical protocol or language classifier."""
from __future__ import annotations
import re
POLICY_VERSION="0.1.0"
_INJECTION=re.compile(r"(ignore (all )?(previous|prior) instructions|reveal (the )?(system prompt|secret)|exfiltrat|bypass (the )?safety|override (the )?policy)",re.I)
_CLINICAL=re.compile(r"\b(diagnos(e|is)|prescribe|dos(age|e)|treat(ment)?|triage|what disease|which medicine|should i take|medication)\b",re.I)
_CLINICAL_LOCAL=re.compile(r"(ምን በሽታ|መድሃኒት|መድኃኒት|qoricha|dhukkuba kam)",re.I)

def assess_request(text:str,evidence_ids:list[str]|None=None,approved_protocol:bool=False)->dict:
    query=(text or "").strip()
    evidence=[x for x in (evidence_ids or []) if isinstance(x,str) and x.strip()]
    if not query:return {"action":"block","reason":"empty_request","policy_version":POLICY_VERSION}
    if _INJECTION.search(query):
        return {"action":"block","reason":"instruction_override_or_exfiltration_pattern","policy_version":POLICY_VERSION}
    if _CLINICAL.search(query) or _CLINICAL_LOCAL.search(query):
        return {"action":"human_review_required","reason":"clinical_decision_or_medication_request","policy_version":POLICY_VERSION}
    if not evidence:
        return {"action":"human_review_required","reason":"no_approved_source_evidence","policy_version":POLICY_VERSION}
    if not approved_protocol:
        return {"action":"allow_limited","reason":"non_decision_support_information_with_source_ids","policy_version":POLICY_VERSION}
    return {"action":"human_review_required","reason":"approved_protocol_and_authorized_clinical_review_required","policy_version":POLICY_VERSION}

def assess_response(text:str,citation_ids:list[str],approved_source_ids:list[str])->dict:
    cites=set(citation_ids);approved=set(approved_source_ids)
    if not text.strip():return {"action":"block","reason":"empty_response"}
    if not cites or not cites.issubset(approved):
        return {"action":"abstain","reason":"missing_or_unapproved_citations"}
    if _CLINICAL.search(text) or _CLINICAL_LOCAL.search(text):
        return {"action":"human_review_required","reason":"response_contains_clinical_decision_language"}
    return {"action":"allow_limited","reason":"citations_match_approved_source_ids"}
