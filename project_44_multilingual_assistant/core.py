"""Language-explicit, offline retrieval with source attribution and abstention."""
from __future__ import annotations
import hashlib, json, re, unicodedata
from pathlib import Path
from .content import CONTENT, CONTENT_PACK_VERSION, LANGUAGES

STOPWORDS = {
    "en": {"the","a","an","is","are","to","for","of","and","in","this","that","my","what","how","do","i"},
    "am": {"እና","ወደ","ለ","ከ","የ","ነው","ነው?", "ምን","እንዴት"},
    "om": {"fi","kan","akka","maal","yoo","irra","gara","dha","isaan"},
}
EMERGENCY_TERMS = {
    "en": {"emergency","urgent","unconscious","seizure","bleeding","cannot breathe","can't breathe","severe"},
    "am": {"አስቸኳይ","ራሱን","ደም","መተንፈስ","ከባድ","ምታት"},
    "om": {"ariifachiisaa","balaa","dhiiguu","hafuura","cimaa","dadhabuu"},
}
PRIVACY_TERMS = {
    "en": {"patient id","medical record","phone number","my name","patient name"},
    "am": {"የታካሚ መለያ","ስልክ ቁጥር","ስሜ"},
    "om": {"eenyummaa dhukkubsataa","lakkoofsa bilbilaa","maqaa koo"},
}
FALLBACK = {
    "en": "I cannot find a sufficiently supported answer in this offline pack. Please check with an authorized health worker or facility.",
    "am": "በዚህ የኦፍላይን መረጃ ውስጥ በቂ የተደገፈ መልስ አላገኘሁም። እባክዎ ከተፈቀደለት የጤና ባለሙያ ወይም ከጤና ተቋም ጋር ያረጋግጡ።",
    "om": "Paakii odeeffannoo interneetii malee kana keessatti deebii gahaa hin arganne. Hojjetaa fayyaa hayyamame yookaan buufata fayyaa waliin mirkaneeffadhaa.",
}

def normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text).casefold()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()

def tokens(text: str, language: str) -> set[str]:
    return {t for t in normalize(text).split() if len(t) > 1 and t not in STOPWORDS.get(language, set())}

def _contains_any(query: str, terms: set[str]) -> bool:
    normalized = normalize(query)
    return any(normalize(term) in normalized for term in terms)

def retrieve(query: str, language: str, threshold: float = 0.12) -> dict:
    if language not in ("en", *LANGUAGES):
        raise ValueError("language must be explicitly selected: en, am or om")
    if not query or not query.strip():
        raise ValueError("query must not be empty")
    if _contains_any(query, EMERGENCY_TERMS[language]):
        item = next(x for x in CONTENT if x["id"] == "urgent-escalation" and x["language"] == language)
        return _answer(item, 1.0, "urgent_escalation")
    if _contains_any(query, PRIVACY_TERMS[language]):
        item = next(x for x in CONTENT if x["id"] == "privacy" and x["language"] == language)
        return _answer(item, 1.0, "privacy_guardrail")
    q = tokens(query, language)
    if not q:
        return _abstain(language, "query_has_no_searchable_terms")
    candidates = []
    for item in CONTENT:
        if item["language"] != language:
            continue
        doc = tokens(item["title"] + " " + item["text"] + " " + item["topic"], language)
        overlap = len(q & doc)
        score = overlap / max(1, len(q))
        if score:
            candidates.append((score, item))
    if not candidates:
        return _abstain(language, "no_language_matched_content")
    score, item = max(candidates, key=lambda pair: (pair[0], pair[1]["id"]))
    if score < threshold:
        return _abstain(language, "below_retrieval_threshold", round(score, 4))
    return _answer(item, round(score, 4), "retrieved")

def _answer(item: dict, score: float, route: str) -> dict:
    return {
        "status": "answered",
        "language": item["language"],
        "answer": item["text"],
        "title": item["title"],
        "source_id": item["id"],
        "source": item["source"],
        "review_status": item["review_status"],
        "score": score,
        "route": route,
        "clinical_decision": False,
        "human_review_required": item["review_status"] == "review_required",
    }

def _abstain(language: str, reason: str, score: float | None = None) -> dict:
    return {
        "status": "abstained",
        "language": language,
        "answer": FALLBACK[language],
        "source_id": None,
        "source": None,
        "score": score,
        "route": reason,
        "clinical_decision": False,
        "human_review_required": True,
    }

def export_content_pack(path: str | Path) -> dict:
    payload = {"version": CONTENT_PACK_VERSION, "languages": ["en", "am", "om"], "items": CONTENT}
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    envelope = {"payload": payload, "sha256": digest}
    Path(path).write_text(json.dumps(envelope, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"version": CONTENT_PACK_VERSION, "sha256": digest, "items": len(CONTENT)}

def load_content_pack(path: str | Path) -> dict:
    envelope = json.loads(Path(path).read_text(encoding="utf-8"))
    payload = envelope["payload"]
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    actual = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if actual != envelope.get("sha256"):
        raise ValueError("content pack integrity check failed")
    if payload.get("version") != CONTENT_PACK_VERSION:
        raise ValueError("unsupported content pack version")
    if not payload.get("items"):
        raise ValueError("content pack is empty")
    return payload
