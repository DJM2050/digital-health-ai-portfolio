"""SQLite-backed workflow state machine for synthetic HEW task records."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class WorkflowError(ValueError):
    """A domain or state-transition rule was violated."""


class VersionConflict(WorkflowError):
    """The caller attempted to update a stale workflow version."""


STATUSES = {"assigned", "in_progress", "saved", "submitted", "accepted", "rejected", "needs_review"}
TRANSITIONS = {
    "assigned": {"in_progress"},
    "in_progress": {"saved", "submitted"},
    "saved": {"in_progress", "submitted"},
    "submitted": {"accepted", "rejected", "needs_review"},
    "needs_review": {"accepted", "rejected"},
    "rejected": {"in_progress"},
    "accepted": set(),
}
FIELD_WORKER = {("assigned", "in_progress"), ("in_progress", "saved"),
                ("saved", "in_progress"), ("in_progress", "submitted"),
                ("saved", "submitted"), ("rejected", "in_progress")}
SUPERVISOR = {("submitted", "accepted"), ("submitted", "rejected"),
              ("submitted", "needs_review"), ("needs_review", "accepted"),
              ("needs_review", "rejected")}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _digest(value: dict[str, Any]) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


class WorkflowEngine:
    def __init__(self, database_path: str = "project02-workflow.sqlite3"):
        self.database_path = database_path
        Path(database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS tasks (
              task_id TEXT PRIMARY KEY, task_type TEXT NOT NULL, facility_code TEXT NOT NULL,
              assigned_to TEXT NOT NULL, status TEXT NOT NULL, version INTEGER NOT NULL,
              payload_json TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS workflow_audit (
              event_id INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT NOT NULL,
              from_status TEXT, to_status TEXT NOT NULL, actor_id TEXT NOT NULL,
              actor_role TEXT NOT NULL, version INTEGER NOT NULL, event_key TEXT NOT NULL UNIQUE,
              created_at TEXT NOT NULL,
              FOREIGN KEY(task_id) REFERENCES tasks(task_id)
            );
            """)

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database_path, timeout=10, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA journal_mode=WAL")
        return db

    @staticmethod
    def _record(row: sqlite3.Row) -> dict[str, Any]:
        return {"task_id": row["task_id"], "task_type": row["task_type"],
                "facility_code": row["facility_code"], "assigned_to": row["assigned_to"],
                "status": row["status"], "version": row["version"],
                "payload": json.loads(row["payload_json"]),
                "created_at": row["created_at"], "updated_at": row["updated_at"]}

    def create_task(self, *, task_type: str, facility_code: str, assigned_to: str,
                    payload: dict[str, Any], actor_id: str) -> dict[str, Any]:
        for name, value, limit in (("task_type", task_type, 80), ("facility_code", facility_code, 32),
                                   ("assigned_to", assigned_to, 128), ("actor_id", actor_id, 128)):
            if not isinstance(value, str) or not value.strip() or len(value) > limit:
                raise WorkflowError(f"{name} is required and must be within {limit} characters")
        if not isinstance(payload, dict):
            raise WorkflowError("payload must be a JSON object")
        if len(json.dumps(payload, ensure_ascii=False)) > 100_000:
            raise WorkflowError("payload exceeds the 100 KB demonstration limit")
        task_id, now = str(uuid.uuid4()), _now()
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("INSERT INTO tasks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                       (task_id, task_type, facility_code, assigned_to, "assigned", 1,
                        json.dumps(payload, sort_keys=True, ensure_ascii=False), now, now))
            db.execute("INSERT INTO workflow_audit(task_id, from_status, to_status, actor_id, actor_role, version, event_key, created_at) VALUES (?, NULL, 'assigned', ?, 'field_worker', 1, ?, ?)",
                       (task_id, actor_id, f"create:{task_id}", now))
            row = db.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
            db.commit()
        return self._record(row)

    def get_task(self, task_id: str) -> dict[str, Any] | None:
        with self._connect() as db:
            row = db.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
        return self._record(row) if row else None

    def transition(self, *, task_id: str, target: str, actor_id: str, actor_role: str,
                   expected_version: int, idempotency_key: str) -> dict[str, Any]:
        if target not in STATUSES:
            raise WorkflowError("unknown target status")
        if actor_role not in {"field_worker", "supervisor"}:
            raise WorkflowError("actor role is not permitted")
        if not idempotency_key or len(idempotency_key) > 128:
            raise WorkflowError("a stable idempotency key is required")
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            prior = db.execute("SELECT task_id, to_status, actor_id, actor_role FROM workflow_audit WHERE event_key=?", (idempotency_key,)).fetchone()
            if prior:
                if (prior["task_id"], prior["to_status"], prior["actor_id"], prior["actor_role"]) != (task_id, target, actor_id, actor_role):
                    db.rollback()
                    raise WorkflowError("idempotency key was already used for a different transition request")
                row = db.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
                db.commit()
                return self._record(row)
            row = db.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
            if not row:
                db.rollback()
                return None
            if row["version"] != expected_version:
                db.rollback()
                raise VersionConflict(f"stale version: expected {expected_version}, current {row['version']}")
            pair = (row["status"], target)
            allowed = FIELD_WORKER if actor_role == "field_worker" else SUPERVISOR
            if target not in TRANSITIONS[row["status"]] or pair not in allowed:
                db.rollback()
                raise WorkflowError(f"transition {row['status']} -> {target} is not allowed for {actor_role}")
            if not actor_id or len(actor_id) > 128:
                db.rollback()
                raise WorkflowError("actor_id is required")
            version, now = row["version"] + 1, _now()
            db.execute("UPDATE tasks SET status=?, version=?, updated_at=? WHERE task_id=?",
                       (target, version, now, task_id))
            # Audit records contain identity/transition metadata only, never task payload values.
            db.execute("INSERT INTO workflow_audit(task_id, from_status, to_status, actor_id, actor_role, version, event_key, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                       (task_id, row["status"], target, actor_id, actor_role, version, idempotency_key, now))
            updated = db.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
            db.commit()
        return self._record(updated)

    def audit_trail(self, task_id: str) -> list[dict[str, Any]]:
        with self._connect() as db:
            rows = db.execute("SELECT event_id, task_id, from_status, to_status, actor_id, actor_role, version, created_at FROM workflow_audit WHERE task_id=? ORDER BY event_id", (task_id,)).fetchall()
        return [dict(row) for row in rows]
