from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class WorkflowLedger:
    """Payload-free SQLite execution journal with a per-run hash-chained event history."""

    def __init__(self, database_path: str):
        self.database_path = database_path
        if database_path != ":memory:":
            Path(database_path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 10000")
        return connection

    @contextmanager
    def _connection(self):
        db = self._connect()
        try:
            with db:
                yield db
        finally:
            db.close()

    @staticmethod
    def _canonical_event(event: dict[str, Any]) -> str:
        return json.dumps(event, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

    @classmethod
    def _digest(cls, event: dict[str, Any]) -> str:
        return hashlib.sha256(cls._canonical_event(event).encode("utf-8")).hexdigest()

    @staticmethod
    def _event_material(row: sqlite3.Row | dict[str, Any]) -> dict[str, Any]:
        return {
            "event_id": row["event_id"],
            "run_id": row["run_id"],
            "attempt": row["attempt"],
            "sequence": row["sequence"],
            "step": row["step"],
            "system": row["system"],
            "status": row["status"],
            "http_status": row["http_status"],
            "retryable": row["retryable"],
            "safe_metadata": row["safe_metadata"],
            "created_at": row["created_at"],
            "previous_hash": row["previous_hash"],
        }

    def _initialize(self) -> None:
        with self._connection() as db:
            db.execute("PRAGMA journal_mode = WAL")
            db.execute("""
                CREATE TABLE IF NOT EXISTS workflow_runs (
                    run_id TEXT PRIMARY KEY,
                    request_fingerprint TEXT NOT NULL,
                    status TEXT NOT NULL,
                    attempt INTEGER NOT NULL DEFAULT 0,
                    started_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    completed_at TEXT
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS workflow_events (
                    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL REFERENCES workflow_runs(run_id),
                    attempt INTEGER NOT NULL,
                    sequence INTEGER NOT NULL,
                    step TEXT NOT NULL,
                    system TEXT NOT NULL,
                    status TEXT NOT NULL,
                    http_status INTEGER,
                    retryable INTEGER,
                    safe_metadata TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL,
                    previous_hash TEXT NOT NULL DEFAULT '',
                    event_hash TEXT NOT NULL DEFAULT '',
                    UNIQUE(run_id, attempt, sequence)
                )
            """)
            columns = {row["name"] for row in db.execute("PRAGMA table_info(workflow_events)").fetchall()}
            legacy_schema = "event_hash" not in columns or "previous_hash" not in columns
            if "previous_hash" not in columns:
                db.execute("ALTER TABLE workflow_events ADD COLUMN previous_hash TEXT NOT NULL DEFAULT ''")
            if "event_hash" not in columns:
                db.execute("ALTER TABLE workflow_events ADD COLUMN event_hash TEXT NOT NULL DEFAULT ''")
            db.execute("CREATE INDEX IF NOT EXISTS idx_workflow_events_run ON workflow_events(run_id, attempt, sequence)")
            if legacy_schema:
                # One-time migration for journals created before hash chaining existed.
                previous_by_run: dict[str, str] = {}
                rows = db.execute("SELECT * FROM workflow_events ORDER BY run_id, event_id").fetchall()
                for row in rows:
                    previous_hash = previous_by_run.get(row["run_id"], "")
                    material = self._event_material(row)
                    material["previous_hash"] = previous_hash
                    event_hash = self._digest(material)
                    db.execute(
                        "UPDATE workflow_events SET previous_hash=?, event_hash=? WHERE event_id=?",
                        (previous_hash, event_hash, row["event_id"]),
                    )
                    previous_by_run[row["run_id"]] = event_hash
            db.execute("""
                CREATE TRIGGER IF NOT EXISTS workflow_events_no_update
                BEFORE UPDATE ON workflow_events
                BEGIN SELECT RAISE(ABORT, 'workflow event history is append-only'); END
            """)
            db.execute("""
                CREATE TRIGGER IF NOT EXISTS workflow_events_no_delete
                BEFORE DELETE ON workflow_events
                BEGIN SELECT RAISE(ABORT, 'workflow event history is append-only'); END
            """)

    def start(self, run_id: str, request_fingerprint: str) -> int:
        now = utc_now()
        with self._connection() as db:
            existing = db.execute(
                "SELECT request_fingerprint, attempt FROM workflow_runs WHERE run_id = ?", (run_id,)
            ).fetchone()
            if existing and existing["request_fingerprint"] != request_fingerprint:
                raise ValueError("The workflow run ID is already associated with a different request fingerprint.")
            if existing:
                attempt = int(existing["attempt"]) + 1
                db.execute(
                    "UPDATE workflow_runs SET status='running', attempt=?, updated_at=?, completed_at=NULL WHERE run_id=?",
                    (attempt, now, run_id),
                )
            else:
                attempt = 1
                db.execute(
                    "INSERT INTO workflow_runs(run_id, request_fingerprint, status, attempt, started_at, updated_at) VALUES(?,?, 'running', ?, ?, ?)",
                    (run_id, request_fingerprint, attempt, now, now),
                )
            return attempt

    def record(
        self,
        run_id: str,
        attempt: int,
        sequence: int,
        step: str,
        system: str,
        status: str,
        http_status: int | None = None,
        retryable: bool | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        now = utc_now()
        allowed = {"standard", "validation_level", "record_id", "version", "replayed",
                   "incidents_considered", "accepted_observations", "overall_status"}
        safe_metadata = {
            key: value for key, value in (metadata or {}).items()
            if key in allowed and isinstance(value, (str, int, float, bool, type(None)))
        }
        metadata_json = json.dumps(safe_metadata, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        retryable_value = None if retryable is None else int(retryable)
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            previous = db.execute(
                "SELECT event_hash FROM workflow_events WHERE run_id=? ORDER BY event_id DESC LIMIT 1",
                (run_id,),
            ).fetchone()
            previous_hash = previous["event_hash"] if previous else ""
            event_id = int(db.execute("SELECT COALESCE(MAX(event_id), 0) + 1 FROM workflow_events").fetchone()[0])
            material = {
                "event_id": event_id, "run_id": run_id, "attempt": attempt,
                "sequence": sequence, "step": step, "system": system, "status": status,
                "http_status": http_status, "retryable": retryable_value,
                "safe_metadata": metadata_json, "created_at": now, "previous_hash": previous_hash,
            }
            event_hash = self._digest(material)
            db.execute(
                """INSERT INTO workflow_events
                   (event_id, run_id, attempt, sequence, step, system, status, http_status,
                    retryable, safe_metadata, created_at, previous_hash, event_hash)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (event_id, run_id, attempt, sequence, step, system, status, http_status,
                 retryable_value, metadata_json, now, previous_hash, event_hash),
            )
            run_status = "partial_failure" if status == "failed" and sequence > 1 else "failed" if status == "failed" else "running"
            db.execute("UPDATE workflow_runs SET status=?, updated_at=? WHERE run_id=?", (run_status, now, run_id))

    def finish(self, run_id: str, status: str) -> None:
        now = utc_now()
        with self._connection() as db:
            db.execute(
                "UPDATE workflow_runs SET status=?, updated_at=?, completed_at=? WHERE run_id=?",
                (status, now, now, run_id),
            )

    def verify_integrity(self, run_id: str) -> dict[str, Any]:
        with self._connection() as db:
            rows = db.execute(
                "SELECT * FROM workflow_events WHERE run_id=? ORDER BY event_id", (run_id,)
            ).fetchall()
        previous_hash = ""
        invalid_event_id = None
        for row in rows:
            material = self._event_material(row)
            expected_previous = previous_hash
            material["previous_hash"] = expected_previous
            expected_hash = self._digest(material)
            if row["previous_hash"] != expected_previous or row["event_hash"] != expected_hash:
                invalid_event_id = row["event_id"]
                break
            previous_hash = row["event_hash"]
        return {
            "run_id": run_id,
            "valid": invalid_event_id is None,
            "event_count": len(rows),
            "first_invalid_event_id": invalid_event_id,
            "head_hash": previous_hash if invalid_event_id is None else None,
            "verification": "sha256_per_run_hash_chain",
        }

    def verify_all_integrity(self) -> dict[str, Any]:
        with self._connection() as db:
            run_ids = [row["run_id"] for row in db.execute(
                "SELECT run_id FROM workflow_runs ORDER BY run_id"
            ).fetchall()]
        results = [self.verify_integrity(run_id) for run_id in run_ids]
        return {
            "valid": all(item["valid"] for item in results),
            "run_count": len(results),
            "event_count": sum(item["event_count"] for item in results),
            "invalid_runs": [item["run_id"] for item in results if not item["valid"]],
        }

    def backup_to(self, destination_path: str) -> dict[str, Any]:
        """Create a consistent SQLite backup and verify every copied run's event chain."""
        if self.database_path == ":memory:":
            raise ValueError("File-backed ledger is required for backup.")
        source_path = str(Path(self.database_path).resolve())
        target_path = str(Path(destination_path).resolve())
        if source_path == target_path:
            raise ValueError("Backup destination must differ from the source ledger.")
        Path(target_path).parent.mkdir(parents=True, exist_ok=True)
        target = sqlite3.connect(target_path, timeout=10)
        try:
            with self._connection() as source:
                source.backup(target)
        finally:
            target.close()
        backup_ledger = WorkflowLedger(target_path)
        verification = backup_ledger.verify_all_integrity()
        if not verification["valid"]:
            raise RuntimeError("Backup integrity verification failed.")
        return {"destination": target_path, **verification}

    def get(self, run_id: str) -> dict[str, Any] | None:
        with self._connection() as db:
            run = db.execute("SELECT * FROM workflow_runs WHERE run_id=?", (run_id,)).fetchone()
            if run is None:
                return None
            events = db.execute(
                """SELECT * FROM workflow_events WHERE run_id=? AND attempt=? ORDER BY sequence""",
                (run_id, run["attempt"]),
            ).fetchall()
            return {
                "run_id": run["run_id"],
                "request_fingerprint": run["request_fingerprint"],
                "status": run["status"],
                "attempt": run["attempt"],
                "started_at": run["started_at"],
                "updated_at": run["updated_at"],
                "completed_at": run["completed_at"],
                "trace": [
                    {
                        "sequence": event["sequence"], "step": event["step"],
                        "system": event["system"], "status": event["status"],
                        "http_status": event["http_status"],
                        "retryable": None if event["retryable"] is None else bool(event["retryable"]),
                        "metadata": json.loads(event["safe_metadata"]),
                        "created_at": event["created_at"],
                        "previous_hash": event["previous_hash"],
                        "event_hash": event["event_hash"],
                    } for event in events
                ],
                "integrity": self.verify_integrity(run_id),
            }
