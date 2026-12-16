"""Project 42: durable, synthetic offline-sync ingestion service.

This is a portfolio reference implementation. Never submit real patient data.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field


class AndroidSyncEnvelope(BaseModel):
    id: str = Field(min_length=1, max_length=128)
    schemaVersion: int = Field(ge=1, le=1)
    workflowType: str = Field(min_length=1, max_length=80)
    facilityCode: str = Field(min_length=2, max_length=32)
    capturedAtEpochMs: int = Field(gt=0)
    payload: str = Field(min_length=2, max_length=100_000)


class SyncEnvelope(BaseModel):
    record_id: str = Field(min_length=1, max_length=128)
    expected_version: int = Field(ge=0)
    payload: dict[str, Any]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def canonical_hash(value: dict[str, Any]) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def create_app(database_path: str | None = None, token: str | None = None) -> FastAPI:
    db_path = database_path or os.getenv("SYNC_DATABASE_PATH", "project42-sync.sqlite3")
    expected_token = token if token is not None else os.getenv("SYNC_API_TOKEN", "")

    def connect() -> sqlite3.Connection:
        connection = sqlite3.connect(db_path, timeout=10, isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA journal_mode = WAL")
        return connection

    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS encounters (
            record_id TEXT PRIMARY KEY,
            version INTEGER NOT NULL,
            payload_json TEXT NOT NULL,
            payload_hash TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sync_events (
            idempotency_key TEXT PRIMARY KEY,
            request_hash TEXT NOT NULL,
            record_id TEXT NOT NULL,
            response_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS audit_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_id TEXT NOT NULL,
            action TEXT NOT NULL,
            record_id TEXT NOT NULL,
            outcome TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """)

    app = FastAPI(
        title="Project 42 — Offline Sync Ingestion Service",
        version="0.1.0",
        description="Durable idempotent sync endpoint for synthetic offline-first field workflows.",
    )
    app.state.database_path = db_path

    def authorize(authorization: str | None = Header(default=None)) -> None:
        if not expected_token:
            raise HTTPException(status_code=503, detail="Sync authentication is not configured.")
        if authorization != f"Bearer {expected_token}":
            raise HTTPException(status_code=401, detail="Valid bearer token required.")

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    def audit(db: sqlite3.Connection, request_id: str, record_id: str, outcome: str) -> None:
        # Audit metadata only: no payload, patient fields, token, or raw idempotency key.
        db.execute(
            "INSERT INTO audit_events(request_id, action, record_id, outcome, created_at) VALUES (?, ?, ?, ?, ?)",
            (request_id, "encounter.sync", record_id, outcome, utc_now()),
        )

    @app.get("/health/live")
    def liveness():
        return {"status": "ok", "service": "project-42", "data_mode": "synthetic-only"}

    @app.post("/v1/sync/encounters", dependencies=[Depends(authorize)])
    def sync_encounter(envelope: SyncEnvelope, request: Request,
                       idempotency_key: str = Header(alias="Idempotency-Key", min_length=8, max_length=128)):
        request_body = envelope.model_dump()
        request_hash = canonical_hash(request_body)
        payload_json = json.dumps(envelope.payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        payload_hash = hashlib.sha256(payload_json.encode("utf-8")).hexdigest()
        request_id = request.state.request_id

        with connect() as db:
            db.execute("BEGIN IMMEDIATE")
            prior = db.execute(
                "SELECT request_hash, response_json FROM sync_events WHERE idempotency_key = ?",
                (idempotency_key,),
            ).fetchone()
            if prior:
                if prior["request_hash"] != request_hash:
                    audit(db, request_id, envelope.record_id, "idempotency_key_reuse_rejected")
                    db.commit()
                    raise HTTPException(status_code=409, detail={
                        "code": "IDEMPOTENCY_KEY_REUSED",
                        "message": "This idempotency key was already used for a different request.",
                    })
                replay = json.loads(prior["response_json"])
                replay["replayed"] = True
                db.commit()
                return replay

            current = db.execute(
                "SELECT version FROM encounters WHERE record_id = ?", (envelope.record_id,)
            ).fetchone()
            actual_version = current["version"] if current else 0
            if envelope.expected_version != actual_version:
                audit(db, request_id, envelope.record_id, "version_conflict")
                db.commit()
                raise HTTPException(status_code=409, detail={
                    "code": "VERSION_CONFLICT",
                    "expected_version": envelope.expected_version,
                    "actual_version": actual_version,
                    "message": "Refresh the record and resolve the conflict before retrying.",
                })

            next_version = actual_version + 1
            db.execute(
                """INSERT INTO encounters(record_id, version, payload_json, payload_hash, updated_at)
                   VALUES (?, ?, ?, ?, ?)
                   ON CONFLICT(record_id) DO UPDATE SET
                     version=excluded.version, payload_json=excluded.payload_json,
                     payload_hash=excluded.payload_hash, updated_at=excluded.updated_at""",
                (envelope.record_id, next_version, payload_json, payload_hash, utc_now()),
            )
            response_body = {
                "record_id": envelope.record_id,
                "version": next_version,
                "status": "accepted",
                "replayed": False,
            }
            db.execute(
                "INSERT INTO sync_events(idempotency_key, request_hash, record_id, response_json, created_at) VALUES (?, ?, ?, ?, ?)",
                (idempotency_key, request_hash, envelope.record_id,
                 json.dumps(response_body, separators=(",", ":")), utc_now()),
            )
            audit(db, request_id, envelope.record_id, "accepted")
            db.commit()
            return response_body

    @app.post("/api/v1/encounters", status_code=201, dependencies=[Depends(authorize)])
    def sync_android_contract(
        envelope: AndroidSyncEnvelope,
        request: Request,
        idempotency_key: str = Header(alias="Idempotency-Key", min_length=8, max_length=128),
    ):
        """Accept the exact Project 36 Android outbox contract."""
        try:
            payload_object = json.loads(envelope.payload)
        except json.JSONDecodeError:
            raise HTTPException(status_code=422, detail="payload must contain a JSON object")
        if not isinstance(payload_object, dict):
            raise HTTPException(status_code=422, detail="payload must contain a JSON object")
        if not envelope.facilityCode.replace("_", "").replace("-", "").isalnum():
            raise HTTPException(status_code=422, detail="facilityCode must be an opaque synthetic code")
        mapped = SyncEnvelope(
            record_id=envelope.id,
            expected_version=0,
            payload={
                "schemaVersion": envelope.schemaVersion,
                "workflowType": envelope.workflowType,
                "facilityCode": envelope.facilityCode,
                "capturedAtEpochMs": envelope.capturedAtEpochMs,
                "data": payload_object,
            },
        )
        result = sync_encounter(mapped, request, idempotency_key)
        return {
            "id": result["record_id"],
            "version": result["version"],
            "status": result["status"],
            "replayed": result["replayed"],
        }

    @app.get("/v1/sync/encounters/{record_id}/version", dependencies=[Depends(authorize)])
    def encounter_version(record_id: str):
        with connect() as db:
            row = db.execute("SELECT version FROM encounters WHERE record_id = ?", (record_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Record not found.")
        return {"record_id": record_id, "version": row["version"]}

    return app


app = create_app()
