import re
from collections import Counter
from app.data.knowledge_base import DOCUMENTS

STOPWORDS = {"the","and","for","what","with","from","that","this","are","is","how","does","can","into","about"}

def tokenize(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS and len(w) > 2]

class LocalRetriever:
    """Transparent lexical fallback; replace with evaluated embeddings for production."""
    def search(self, query: str, top_k: int = 3) -> list[dict]:
        q = Counter(tokenize(query))
        if not q:
            return []
        scored = []
        for doc in DOCUMENTS:
            words = Counter(tokenize(doc["title"] + " " + doc["topic"] + " " + doc["text"]))
            overlap = sum(min(count, words[token]) for token, count in q.items())
            score = overlap / max(1, sum(q.values()))
            if score > 0:
                scored.append({**doc, "score": round(min(score, 1.0), 4)})
        return sorted(scored, key=lambda d: d["score"], reverse=True)[:top_k]
