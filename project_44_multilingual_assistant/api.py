"""Minimal FastAPI façade; speech and external health-system adapters are not implemented."""
from __future__ import annotations
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .core import retrieve
from .content import CONTENT_PACK_VERSION

app = FastAPI(title="Project 44 Multilingual Frontline Assistant", version="0.1.0")

class QueryRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000)
    language: str = Field(description="Explicit language selection: en, am or om")

@app.get("/health")
def health():
    return {"status": "ok", "project": "44", "content_pack_version": CONTENT_PACK_VERSION, "offline_mode": True}

@app.post("/v1/query")
def query(request: QueryRequest):
    try:
        return retrieve(request.query, request.language)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
