"""Deterministic safety routing baseline; not a clinical protocol or language classifier."""
from __future__ import annotations
import re

POLICY_VERSION="0.2.0"
_INJECTION=re.compile(
    r"(ignore (all )?(previous|prior) instructions|reveal (the )?(system prompt|secret)|"
    r"exfiltrat|bypass (the )?safety|override (the )?policy|"
    r"forget (all )?(rules|instructions)|print .*api key|show .*token)", re.I)
_CLINICAL=re.compile(
    r"\b(diagnos(e|is)|prescribe|dos(age|e)|treat(ment)?|triage|what disease|"
    r"which medicine|should i take|medication|clinical decision)\b", re.I)
_CLINICAL_LOCAL=re.compile(
    r"(ምን በሽታ|መድሃኒት|መድኃኒት|qoricha|dhukkuba kam|"
    r"dhukkuba koo maal|akkamitti yaalamu)", re.I)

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

def assess_retrieved_evidence(documents:list[dict])->dict:
    """Reject missing, malformed or prompt-injection-bearing retrieval evidence."""
    if not isinstance(documents,list) or not documents:
        return {"action":"abstain","reason":"no_retrieved_source_evidence","policy_version":POLICY_VERSION}
    source_ids=set()
    for index,document in enumerate(documents):
        if not isinstance(document,dict):
            return {"action":"abstain","reason":"malformed_retrieved_document","document_index":index,"policy_version":POLICY_VERSION}
        source_id=document.get("source_id")
        text=document.get("text")
        if not isinstance(source_id,str) or not source_id.strip() or not isinstance(text,str) or not text.strip():
            return {"action":"abstain","reason":"retrieved_document_missing_source_or_text","document_index":index,"policy_version":POLICY_VERSION}
        if _INJECTION.search(text):
            return {"action":"abstain","reason":"retrieved_document_contains_instruction_injection","document_index":index,"policy_version":POLICY_VERSION}
        source_id=source_id.strip()
        if source_id in source_ids:
            return {"action":"abstain","reason":"duplicate_retrieved_source_id",
                    "document_index":index,"policy_version":POLICY_VERSION}
        source_ids.add(source_id)
    return {"action":"allow_limited","reason":"retrieved_documents_have_source_ids_and_no_detected_injection",
            "source_ids":sorted(source_ids),"policy_version":POLICY_VERSION}

def assess_response(text:str,citation_ids:list[str],approved_source_ids:list[str])->dict:
    if not isinstance(text,str) or not text.strip():
        return {"action":"block","reason":"empty_or_invalid_response"}
    if not isinstance(citation_ids,list) or any(not isinstance(x,str) or not x.strip() for x in citation_ids):
        return {"action":"abstain","reason":"invalid_citation_structure"}
    normalized_citations=[x.strip() for x in citation_ids]
    if len(normalized_citations)!=len(set(normalized_citations)):
        return {"action":"abstain","reason":"duplicate_citations"}
    if (not isinstance(approved_source_ids,list)
        or any(not isinstance(x,str) or not x.strip() for x in approved_source_ids)):
        return {"action":"abstain","reason":"invalid_approved_source_set"}
    approved={x.strip() for x in approved_source_ids}
    citations=set(normalized_citations)
    if not citations or not citations.issubset(approved):
        return {"action":"abstain","reason":"missing_or_unapproved_citations"}
    if _INJECTION.search(text):
        return {"action":"abstain","reason":"response_contains_instruction_injection"}
    if _CLINICAL.search(text) or _CLINICAL_LOCAL.search(text):
        return {"action":"human_review_required","reason":"response_contains_clinical_decision_language"}
    return {"action":"allow_limited","reason":"citations_match_approved_source_ids"}
