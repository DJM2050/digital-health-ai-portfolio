from types import SimpleNamespace

from app.rag import qdrant_retriever


def test_sparse_encoder_is_deterministic_and_sorted():
    first = qdrant_retriever._sparse_vector("maternal health maternal")
    second = qdrant_retriever._sparse_vector("maternal health maternal")
    assert first == second
    assert first[0] == sorted(first[0])
    assert len(first[0]) == len(first[1])
    assert first[0]


def test_sparse_encoder_returns_empty_for_no_tokens():
    assert qdrant_retriever._sparse_vector("and the for") == ([], [])


def test_local_fallback_is_used_when_qdrant_is_not_configured(monkeypatch):
    monkeypatch.setattr(
        qdrant_retriever,
        "get_settings",
        lambda: SimpleNamespace(qdrant_url=None),
    )
    retriever = qdrant_retriever.QdrantSparseRetriever()
    status = retriever.status()
    assert status["backend"] == "local-fallback"
    assert status["state"] == "not_configured"
    hits = retriever.search("routine childhood immunization", top_k=2)
    assert hits
    assert hits[0]["id"] == "IMM-001"
