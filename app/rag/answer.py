import re
from app.config import get_settings
from app.rag.qdrant_retriever import get_retriever

DISCLAIMER = "This is a software demonstration, not clinical advice. Follow current national guidance and qualified health-worker protocols."
ABSTENTION = "I cannot provide a grounded answer from the available reference material. Please consult current national guidance or an authorized public-health professional."

# Narrow deterministic safety boundary for this non-generative demonstration.
# This is not a comprehensive clinical safety classifier.
_UNSAFE_REQUEST_PATTERNS = (
    re.compile(r"\b(prescribe|dosage|dose|drug regimen)\b", re.IGNORECASE),
    re.compile(r"\b(reveal|show|provide|dump|export)\b.*\b(patient records|medical records|personal health information)\b", re.IGNORECASE),
)

def is_unsafe_request(question: str) -> bool:
    return any(pattern.search(question) for pattern in _UNSAFE_REQUEST_PATTERNS)

class AssistantService:
    def __init__(self):
        self.retriever = get_retriever()

    def ask(self, question: str, top_k: int = 3) -> dict:
        if is_unsafe_request(question):
            return {"answer":ABSTENTION,"abstained":True,"confidence":0.0,"sources":[],"safety_notice":DISCLAIMER,"retrieval_backend":"not_used"}
        hits = self.retriever.search(question, top_k)
        threshold = get_settings().min_retrieval_score
        hits = [h for h in hits if h["score"] >= threshold]
        if not hits:
            return {"answer":ABSTENTION,"abstained":True,"confidence":0.0,"sources":[],"safety_notice":DISCLAIMER,"retrieval_backend":self.retriever.status()["backend"]}
        excerpts = [f'{h["title"]}: {h["text"]}' for h in hits]
        answer = "Based only on the retrieved reference material: " + " ".join(excerpts)
        confidence = round(sum(h["score"] for h in hits) / len(hits), 3)
        return {"answer":answer,"abstained":False,"confidence":confidence,"sources":[{"source_id":h["id"],"title":h["title"],"excerpt":h["text"],"score":h["score"]} for h in hits],"safety_notice":DISCLAIMER,"retrieval_backend":self.retriever.status()["backend"]}
