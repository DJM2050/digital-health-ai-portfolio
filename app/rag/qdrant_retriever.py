"""Optional Qdrant sparse-vector retrieval with deterministic local fallback.

The sparse encoder is a transparent feature-hashing baseline, not a learned
embedding model. It avoids external model downloads and keeps this demo reproducible.
"""
from __future__ import annotations

import hashlib
import math
import uuid
import time
from collections import Counter
from functools import lru_cache
from typing import Any

from app.config import get_settings
from app.data.knowledge_base import DOCUMENTS
from app.rag.retriever import LocalRetriever, tokenize


def _token_index(token: str) -> int:
    # Qdrant sparse vector indices are non-negative integers.
    return int.from_bytes(hashlib.sha256(token.encode("utf-8")).digest()[:4], "big")


def _sparse_vector(text: str) -> tuple[list[int], list[float]]:
    counts = Counter(tokenize(text))
    if not counts:
        return [], []
    weighted = { _token_index(token): 1.0 + math.log(count) for token, count in counts.items() }
    norm = math.sqrt(sum(value * value for value in weighted.values())) or 1.0
    indices = sorted(weighted)
    return indices, [weighted[index] / norm for index in indices]


class QdrantSparseRetriever:
    """Qdrant-backed sparse retrieval; degrades explicitly to local lexical search."""

    def __init__(self) -> None:
        self.local = LocalRetriever()
        self._client = None
        self._initialized = False
        self._last_attempt = 0.0
        self._status: dict[str, Any] = {
            "backend": "local-fallback",
            "state": "not_configured",
            "reason": "QDRANT_URL is not configured",
        }

    def _initialize(self) -> None:
        if self._initialized:
            if self._status.get("state") != "degraded" or time.monotonic() - self._last_attempt < 15:
                return
        self._initialized = True
        self._last_attempt = time.monotonic()
        settings = get_settings()
        if not settings.qdrant_url:
            return
        try:
            from qdrant_client import QdrantClient, models

            client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key, timeout=5)
            collection = settings.qdrant_collection
            if not client.collection_exists(collection_name=collection):
                client.create_collection(
                    collection_name=collection,
                    vectors_config={},
                    sparse_vectors_config={
                        "text": models.SparseVectorParams(
                            index=models.SparseIndexParams(on_disk=False)
                        )
                    },
                )
            points = []
            for doc in DOCUMENTS:
                indices, values = _sparse_vector(doc["title"] + " " + doc["topic"] + " " + doc["text"])
                points.append(models.PointStruct(
                    id=str(uuid.uuid5(uuid.NAMESPACE_URL, "project35:" + doc["id"])),
                    vector={"text": models.SparseVector(indices=indices, values=values)},
                    payload={key: doc[key] for key in ("id", "title", "topic", "text")},
                ))
            if points:
                client.upsert(collection_name=collection, points=points, wait=True)
            self._client = client
            self._status = {"backend": "qdrant-sparse", "state": "ready", "collection": collection}
        except Exception as exc:
            self._client = None
            self._status = {
                "backend": "local-fallback",
                "state": "degraded",
                "reason": type(exc).__name__,
            }

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        self._initialize()
        if self._client is None:
            return self.local.search(query, top_k)
        try:
            from app.config import get_settings
            from qdrant_client import models

            indices, values = _sparse_vector(query)
            if not indices:
                return []
            response = self._client.query_points(
                collection_name=get_settings().qdrant_collection,
                query=models.SparseVector(indices=indices, values=values),
                using="text",
                limit=top_k,
                with_payload=True,
            )
            results = []
            for point in response.points:
                payload = point.payload or {}
                if not all(key in payload for key in ("id", "title", "topic", "text")):
                    continue
                results.append({
                    "id": payload["id"],
                    "title": payload["title"],
                    "topic": payload["topic"],
                    "text": payload["text"],
                    "score": round(float(point.score), 4),
                })
            return results
        except Exception as exc:
            self._client = None
            self._status = {
                "backend": "local-fallback",
                "state": "degraded",
                "reason": type(exc).__name__,
            }
            return self.local.search(query, top_k)

    def status(self) -> dict[str, Any]:
        self._initialize()
        return dict(self._status)


@lru_cache(maxsize=1)
def get_retriever() -> QdrantSparseRetriever:
    return QdrantSparseRetriever()
