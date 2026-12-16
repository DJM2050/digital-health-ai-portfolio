"""Project 41: secured, configurable integration gateway.

Synthetic-only reference service. No live health system connections are made.
"""
from __future__ import annotations

import json
import os
import sqlite3
import time
import uuid
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel, Field

from project_37_interoperability.validators import (
    validate_dhis2_payload,
    validate_echis_payload,
    validate_fhir_resource,
    parse_hl7v2_message,
)


class JSONPayload(BaseModel):
    payload: dict[str, Any]


class FHIRPayload(BaseModel):
    resource: dict[str, Any]


class HL7Payload(BaseModel):
    message: str = Field(min_length=1, max_length=100_000)


def _load_environment_tokens() -> dict[str, str]:
    raw = os.getenv("PLATFORM_TOKENS", "")
    if not raw:
        return {}
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        raise HTTPException(status_code=503, detail="Platform token configuration is invalid.") from None
    if not isinstance(parsed, dict) or any(not isinstance(k, str) or not isinstance(v, str) for k, v in parsed.items()):
        raise HTTPException(status_code=503, detail="Platform token configuration must map tokens to roles.")
    return parsed


def create_app(
    token_roles_config: dict[str, str] | None = None,
    audit_database_path: str | None = None,
) -> FastAPI:
    """Create an isolated gateway instance with explicit identity and audit configuration."""
    configured_tokens = dict(token_roles_config) if token_roles_config is not None else None
    db_path = audit_database_path if audit_database_path is not None else os.getenv("PLATFORM_AUDIT_DATABASE_PATH", ":memory:")
    durable_audit = db_path != ":memory:"
    sqlite_target = db_path if durable_audit else f"file:project41-{uuid.uuid4().hex}?mode=memory&cache=shared"
    if durable_audit:
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    def open_connection() -> sqlite3.Connection:
        connection = sqlite3.connect(sqlite_target, timeout=10, uri=not durable_audit)
        connection.row_factory = sqlite3.Row
        return connection

    @contextmanager
    def connect():
        connection = open_connection()
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    keeper = open_connection() if not durable_audit else None
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS gateway_audit_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                action TEXT NOT NULL,
                actor_role TEXT NOT NULL,
                request_id TEXT NOT NULL,
                outcome TEXT NOT NULL
            )
        """)
        db.execute("CREATE INDEX IF NOT EXISTS idx_gateway_audit_timestamp ON gateway_audit_events(timestamp)")

    app = FastAPI(
        title="Project 41 — Digital Health Platform Integration Gateway",
        version="0.2.0",
        description="Synthetic reference gateway: role checks, interoperability validation, durable audit events and service metrics.",
    )
    app.state.token_roles_config = configured_tokens
    app.state.audit_database_path = db_path
    app.state.audit_keeper = keeper
    app.state.audit_events = []
    app.state.requests = Counter()
    app.state.latency_ms = []

    def current_tokens() -> dict[str, str]:
        return dict(app.state.token_roles_config) if app.state.token_roles_config is not None else _load_environment_tokens()

    def require_roles(*allowed: str) -> Callable:
        def dependency(request: Request, authorization: str | None = Header(default=None)) -> dict[str, str]:
            if not authorization or not authorization.startswith("Bearer "):
                raise HTTPException(status_code=401, detail="Bearer token required.")
            token = authorization[7:].strip()
            role = current_tokens().get(token)
            if role is None:
                raise HTTPException(status_code=401, detail="Invalid bearer token.")
            if role not in allowed:
                raise HTTPException(status_code=403, detail="Role is not authorized for this operation.")
            return {"role": role}
        return dependency

    def record_event(action: str, actor_role: str, request_id: str, outcome: str) -> None:
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "action": action,
            "actor_role": actor_role,
            "request_id": request_id,
            "outcome": outcome,
        }
        with connect() as db:
            db.execute(
                "INSERT INTO gateway_audit_events(timestamp, action, actor_role, request_id, outcome) VALUES (?, ?, ?, ?, ?)",
                (event["timestamp"], action, actor_role, request_id, outcome),
            )
        app.state.audit_events.append(event)
        del app.state.audit_events[:-500]

    @app.middleware("http")
    async def observe_request(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        request.state.request_id = request_id
        started = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            app.state.requests[f"{request.method} {request.url.path} 500"] += 1
            raise
        elapsed = (time.perf_counter() - started) * 1000
        app.state.latency_ms.append(elapsed)
        del app.state.latency_ms[:-5000]
        app.state.requests[f"{request.method} {request.url.path} {response.status_code}"] += 1
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/health/live")
    def liveness():
        return {"status": "ok", "service": "project-41", "mode": "synthetic-only"}

    @app.get("/health/ready")
    def readiness():
        configured = bool(current_tokens())
        return JSONResponse(
            status_code=200 if configured else 503,
            content={"ready": configured, "authentication_configured": configured,
                     "audit_storage_durable": durable_audit, "live_health_system_connections": False},
        )

    @app.post("/v1/fhir/validate")
    def fhir_validate(body: FHIRPayload, request: Request,
                      actor: dict = Depends(require_roles("integration_engineer", "platform_admin"))):
        result = {"standard": "FHIR R4", "validation_level": "lightweight-structural",
                  **validate_fhir_resource(body.resource)}
        record_event("fhir.validate", actor["role"], request.state.request_id, "valid" if result["valid"] else "invalid")
        return result

    @app.post("/v1/hl7v2/parse")
    def hl7_parse(body: HL7Payload, request: Request,
                  actor: dict = Depends(require_roles("integration_engineer", "platform_admin"))):
        try:
            result = {"standard": "HL7 v2", "scope": "narrow-synthetic-subset",
                      **parse_hl7v2_message(body.message)}
        except ValueError as exc:
            record_event("hl7v2.parse", actor["role"], request.state.request_id, "invalid")
            raise HTTPException(status_code=422, detail={"code": "HL7_MESSAGE_INVALID", "message": str(exc)}) from None
        record_event("hl7v2.parse", actor["role"], request.state.request_id, "valid")
        return result

    @app.post("/v1/dhis2/validate")
    def dhis2_validate(body: JSONPayload, request: Request,
                       actor: dict = Depends(require_roles("integration_engineer", "platform_admin"))):
        result = {"system": "DHIS2", "mode": "payload-shape-only", **validate_dhis2_payload(body.payload)}
        record_event("dhis2.validate", actor["role"], request.state.request_id, "valid" if result["valid"] else "invalid")
        return result

    @app.post("/v1/echis/validate")
    def echis_validate(body: JSONPayload, request: Request,
                       actor: dict = Depends(require_roles("integration_engineer", "platform_admin"))):
        result = {"system": "eCHIS", "mode": "simulated-contract-only", **validate_echis_payload(body.payload)}
        record_event("echis.validate", actor["role"], request.state.request_id, "valid" if result["valid"] else "invalid")
        return result

    @app.get("/v1/audit/events")
    def audit_events(limit: int = 100,
                     actor: dict = Depends(require_roles("platform_admin", "auditor"))):
        if not 1 <= limit <= 500:
            raise HTTPException(status_code=422, detail="limit must be between 1 and 500.")
        with connect() as db:
            rows = db.execute(
                "SELECT timestamp, action, actor_role, request_id, outcome FROM gateway_audit_events ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        events = [dict(row) for row in reversed(rows)]
        return {"events": events, "durable": durable_audit,
                "note": "SQLite audit metadata only; payloads, patient fields and credentials are excluded."}

    @app.get("/metrics", response_class=PlainTextResponse)
    def metrics(actor: dict = Depends(require_roles("platform_admin", "auditor", "read_only"))):
        lines = ["# HELP platform_http_requests_total HTTP requests by method, path and status.",
                 "# TYPE platform_http_requests_total counter"]
        for key, count in sorted(app.state.requests.items()):
            method, path, status = key.split(" ", 2)
            lines.append(f'platform_http_requests_total{{method="{method}",path="{path}",status="{status}"}} {count}')
        latency = app.state.latency_ms
        lines.extend(["# HELP platform_http_request_duration_ms_count Retained request latency observations.",
                      "# TYPE platform_http_request_duration_ms_count gauge",
                      f"platform_http_request_duration_ms_count {len(latency)}"])
        if latency:
            lines.extend(["# HELP platform_http_request_duration_ms_avg Average retained request latency in milliseconds.",
                          "# TYPE platform_http_request_duration_ms_avg gauge",
                          f"platform_http_request_duration_ms_avg {sum(latency) / len(latency):.3f}"])
        return "\n".join(lines) + "\n"

    return app


app = create_app()
# Compatibility exports for existing portfolio tests and examples.
AUDIT_EVENTS = app.state.audit_events
REQUESTS = app.state.requests
LATENCY_MS = app.state.latency_ms
