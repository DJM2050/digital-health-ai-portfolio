"""HTTP API for synthetic continuity and referral tracking."""
import os
from typing import Literal
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from .engine import ContinuityError, ContinuityStore


class CaseCreate(BaseModel):
    synthetic_subject_id: str = Field(min_length=5, max_length=64)
    facility_code: str = Field(min_length=2, max_length=32)

class EventCreate(BaseModel):
    event_type: str
    occurred_at: str
    actor_id: str = Field(min_length=1, max_length=128)
    actor_role: Literal["hew", "facility_worker", "supervisor", "system"]

class ReferralCreate(BaseModel):
    destination_code: str = Field(min_length=1, max_length=64)
    reason_code: str = Field(min_length=1, max_length=64)
    actor_id: str = Field(min_length=1, max_length=128)
    actor_role: Literal["hew", "facility_worker", "supervisor", "system"]
    occurred_at: str

class ReferralTransition(BaseModel):
    target: Literal["acknowledged", "completed", "cancelled"]
    actor_id: str = Field(min_length=1, max_length=128)
    actor_role: Literal["facility_worker", "supervisor", "system"]
    expected_version: int = Field(ge=1)
    occurred_at: str


def create_app(database_path: str | None = None):
    store = ContinuityStore(database_path or os.getenv("PROJECT03_DATABASE_PATH", "project03-continuity.sqlite3"))
    app = FastAPI(title="Project 03 — Maternal & Newborn Continuity Simulator", version="0.1.0",
                  description="Synthetic event and referral tracking only; no clinical rules.")
    app.state.store = store

    @app.get("/health/live")
    def health():
        return {"status": "ok", "project": "03", "data_mode": "synthetic-only"}

    @app.post("/v1/cases", status_code=201)
    def create_case(body: CaseCreate):
        try: return store.create_case(**body.model_dump())
        except ContinuityError as exc: raise HTTPException(422, str(exc)) from exc

    @app.post("/v1/cases/{case_id}/events", status_code=201)
    def record_event(case_id: str, body: EventCreate, idempotency_key: str = Header(alias="Idempotency-Key", min_length=8, max_length=128)):
        try: return store.record_event(case_id=case_id, event_key=idempotency_key, **body.model_dump())
        except ContinuityError as exc: raise HTTPException(422, str(exc)) from exc

    @app.post("/v1/cases/{case_id}/referrals", status_code=201)
    def issue_referral(case_id: str, body: ReferralCreate, idempotency_key: str = Header(alias="Idempotency-Key", min_length=8, max_length=128)):
        try: return store.issue_referral(case_id=case_id, event_key=idempotency_key, **body.model_dump())
        except ContinuityError as exc: raise HTTPException(422, str(exc)) from exc

    @app.post("/v1/referrals/{referral_id}/transitions")
    def transition_referral(referral_id: str, body: ReferralTransition, idempotency_key: str = Header(alias="Idempotency-Key", min_length=8, max_length=128)):
        try: result=store.transition_referral(referral_id=referral_id, event_key=idempotency_key, **body.model_dump())
        except ContinuityError as exc: raise HTTPException(409 if "stale" in str(exc) else 422, str(exc)) from exc
        if result is None: raise HTTPException(404, "referral not found")
        return result

    @app.get("/v1/cases/{case_id}/timeline")
    def timeline(case_id: str):
        events=store.timeline(case_id)
        if not events: raise HTTPException(404, "case not found or no events recorded")
        return {"events": events, "integrity_verified": store.verify_timeline(case_id)}

    return app

app = create_app()
