from pydantic import BaseModel, Field

class AskRequest(BaseModel):
    question: str = Field(min_length=5, max_length=1000)
    top_k: int = Field(default=3, ge=1, le=8)

class SourceEvidence(BaseModel):
    source_id: str
    title: str
    excerpt: str
    score: float

class AskResponse(BaseModel):
    answer: str
    abstained: bool
    confidence: float
    sources: list[SourceEvidence]
    safety_notice: str = "Demonstration only; not clinical advice or decision support."
    retrieval_backend: str = "local-fallback"
