"""Append-only continuity and referral tracking; deliberately contains no clinical rules."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class ContinuityError(ValueError):
    pass


EVENT_TYPES = {
    "antenatal_contact_recorded", "birth_event_recorded",
    "postnatal_contact_recorded", "newborn_contact_recorded",
    "referral_issued", "referral_acknowledged", "referral_completed", "referral_cancelled",
    "care_handoff_recorded", "follow_up_recorded",
}
REFERRAL_STATES = {"issued", "acknowledged", "completed", "cancelled"}
REFERRAL_TRANSITIONS = {
    "issued": {"acknowledged", "cancelled"},
    "acknowledged": {"completed", "cancelled"},
    "completed": set(), "cancelled": set(),
}
ALLOWED_ROLES = {"hew", "facility_worker", "supervisor", "system"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def canonical_hash(value: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


class ContinuityStore:
    def __init__(self, database_path: str = "project03-continuity.sqlite3"):
        self.database_path = database_path
        Path(database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS cases (
              case_id TEXT PRIMARY KEY, synthetic_subject_id TEXT NOT NULL,
              facility_code TEXT NOT NULL, created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS events (
              event_id TEXT PRIMARY KEY, case_id TEXT NOT NULL, event_type TEXT NOT NULL,
              occurred_at TEXT NOT NULL, actor_id TEXT NOT NULL, actor_role TEXT NOT NULL,
              referral_id TEXT, referral_status TEXT, event_key TEXT NOT NULL UNIQUE,
              previous_hash TEXT NOT NULL, event_hash TEXT NOT NULL,
              FOREIGN KEY(case_id) REFERENCES cases(case_id)
            );
            CREATE INDEX IF NOT EXISTS idx_events_case ON events(case_id, occurred_at, event_id);
            CREATE TABLE IF NOT EXISTS referrals (
              referral_id TEXT PRIMARY KEY, case_id TEXT NOT NULL, destination_code TEXT NOT NULL,
              reason_code TEXT NOT NULL, status TEXT NOT NULL, version INTEGER NOT NULL,
              created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
              FOREIGN KEY(case_id) REFERENCES cases(case_id)
            );
            """)

    def _connect(self):
        db = sqlite3.connect(self.database_path, timeout=10, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA journal_mode=WAL")
        return db

    def create_case(self, *, synthetic_subject_id: str, facility_code: str) -> dict[str, Any]:
        for label, value, limit in (("synthetic_subject_id", synthetic_subject_id, 64), ("facility_code", facility_code, 32)):
            if not isinstance(value, str) or not value.strip() or len(value) > limit:
                raise ContinuityError(f"{label} is required and must be within {limit} characters")
        if not synthetic_subject_id.startswith("SYN-"):
            raise ContinuityError("subject identifier must use the SYN- synthetic-data prefix")
        case_id, now = str(uuid.uuid4()), utc_now()
        with self._connect() as db:
            db.execute("INSERT INTO cases VALUES (?, ?, ?, ?)", (case_id, synthetic_subject_id, facility_code, now))
        return {"case_id": case_id, "synthetic_subject_id": synthetic_subject_id,
                "facility_code": facility_code, "created_at": now, "data_mode": "synthetic-only"}

    def _append_event(self, db, *, case_id: str, event_type: str, occurred_at: str,
                      actor_id: str, actor_role: str, event_key: str,
                      referral_id: str | None = None, referral_status: str | None = None):
        if event_type not in EVENT_TYPES:
            raise ContinuityError("unsupported continuity event type")
        if actor_role not in ALLOWED_ROLES or not actor_id or len(actor_id) > 128:
            raise ContinuityError("actor identity or role is invalid")
        if not event_key or len(event_key) > 128:
            raise ContinuityError("a stable event idempotency key is required")
        try:
            parsed = datetime.fromisoformat(occurred_at.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            raise ContinuityError("occurred_at must be an ISO-8601 timestamp")
        if parsed.tzinfo is None:
            raise ContinuityError("occurred_at must include a timezone")
        existing = db.execute("SELECT * FROM events WHERE event_key=?", (event_key,)).fetchone()
        if existing:
            requested = (case_id, event_type, occurred_at, actor_id, actor_role, referral_id, referral_status)
            recorded = tuple(existing[key] for key in ("case_id", "event_type", "occurred_at", "actor_id", "actor_role", "referral_id", "referral_status"))
            if requested != recorded:
                raise ContinuityError("idempotency key was already used for a different event request")
            return {"event_id": existing["event_id"], "event_hash": existing["event_hash"]}
        if not db.execute("SELECT 1 FROM cases WHERE case_id=?", (case_id,)).fetchone():
            raise ContinuityError("case not found")
        previous = db.execute("SELECT event_hash FROM events WHERE case_id=? ORDER BY rowid DESC LIMIT 1", (case_id,)).fetchone()
        previous_hash = previous["event_hash"] if previous else "0" * 64
        event_id = str(uuid.uuid4())
        event = {"event_id": event_id, "case_id": case_id, "event_type": event_type,
                 "occurred_at": occurred_at, "actor_id": actor_id, "actor_role": actor_role,
                 "referral_id": referral_id, "referral_status": referral_status,
                 "previous_hash": previous_hash}
        event_hash = canonical_hash(event)
        db.execute("INSERT INTO events VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                   (event_id, case_id, event_type, occurred_at, actor_id, actor_role,
                    referral_id, referral_status, event_key, previous_hash, event_hash))
        return {"event_id": event_id, "event_hash": event_hash}

    def record_event(self, *, case_id: str, event_type: str, occurred_at: str,
                     actor_id: str, actor_role: str, event_key: str) -> dict[str, Any]:
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            result = self._append_event(db, case_id=case_id, event_type=event_type,
                occurred_at=occurred_at, actor_id=actor_id, actor_role=actor_role, event_key=event_key)
            db.commit()
        return result

    def issue_referral(self, *, case_id: str, destination_code: str, reason_code: str,
                       actor_id: str, actor_role: str, occurred_at: str, event_key: str) -> dict[str, Any]:
        for label, value in (("destination_code", destination_code), ("reason_code", reason_code)):
            if not isinstance(value, str) or not value.strip() or len(value) > 64:
                raise ContinuityError(f"{label} is required and must be within 64 characters")
        referral_id, now = str(uuid.uuid4()), utc_now()
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if not db.execute("SELECT 1 FROM cases WHERE case_id=?", (case_id,)).fetchone():
                db.rollback()
                raise ContinuityError("case not found")
            prior = db.execute("SELECT * FROM events WHERE event_key=?", (event_key,)).fetchone()
            if prior:
                prior_referral = db.execute("SELECT * FROM referrals WHERE referral_id=?", (prior["referral_id"],)).fetchone()
                matches = prior_referral and prior["case_id"] == case_id and prior["event_type"] == "referral_issued" and prior["actor_id"] == actor_id and prior["actor_role"] == actor_role and prior["occurred_at"] == occurred_at and prior_referral["destination_code"] == destination_code and prior_referral["reason_code"] == reason_code
                if not matches:
                    db.rollback()
                    raise ContinuityError("idempotency key was already used for a different referral request")
                db.commit()
                return dict(prior_referral)
            db.execute("INSERT INTO referrals VALUES (?, ?, ?, ?, 'issued', 1, ?, ?)",
                       (referral_id, case_id, destination_code, reason_code, now, now))
            self._append_event(db, case_id=case_id, event_type="referral_issued", occurred_at=occurred_at,
                actor_id=actor_id, actor_role=actor_role, event_key=event_key,
                referral_id=referral_id, referral_status="issued")
            db.commit()
        return self.get_referral(referral_id)

    def transition_referral(self, *, referral_id: str, target: str, actor_id: str,
                            actor_role: str, expected_version: int, occurred_at: str,
                            event_key: str) -> dict[str, Any] | None:
        event_for = {"acknowledged": "referral_acknowledged", "completed": "referral_completed", "cancelled": "referral_cancelled"}
        if target not in event_for:
            raise ContinuityError("invalid referral target status")
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            replay = db.execute("SELECT * FROM events WHERE event_key=?", (event_key,)).fetchone()
            if replay:
                if (replay["referral_id"], replay["event_type"], replay["actor_id"], replay["actor_role"], replay["occurred_at"]) != (referral_id, event_for[target], actor_id, actor_role, occurred_at):
                    db.rollback()
                    raise ContinuityError("idempotency key was already used for a different referral transition")
                row = db.execute("SELECT * FROM referrals WHERE referral_id=?", (referral_id,)).fetchone()
                db.commit()
                return dict(row) if row else None
            row = db.execute("SELECT * FROM referrals WHERE referral_id=?", (referral_id,)).fetchone()
            if not row:
                db.rollback()
                return None
            if row["version"] != expected_version:
                db.rollback()
                raise ContinuityError(f"stale referral version: current version is {row['version']}")
            if target not in REFERRAL_TRANSITIONS[row["status"]]:
                db.rollback()
                raise ContinuityError(f"referral transition {row['status']} -> {target} is not allowed")
            if actor_role not in {"facility_worker", "supervisor", "system"}:
                db.rollback()
                raise ContinuityError("only receiving facility staff, supervisors or system can update referral status")
            self._append_event(db, case_id=row["case_id"], event_type=event_for[target],
                occurred_at=occurred_at, actor_id=actor_id, actor_role=actor_role,
                event_key=event_key, referral_id=referral_id, referral_status=target)
            db.execute("UPDATE referrals SET status=?, version=version+1, updated_at=? WHERE referral_id=?",
                       (target, utc_now(), referral_id))
            updated = db.execute("SELECT * FROM referrals WHERE referral_id=?", (referral_id,)).fetchone()
            db.commit()
        return dict(updated)

    def get_referral(self, referral_id: str):
        with self._connect() as db:
            row = db.execute("SELECT * FROM referrals WHERE referral_id=?", (referral_id,)).fetchone()
        return dict(row) if row else None

    def timeline(self, case_id: str) -> list[dict[str, Any]]:
        with self._connect() as db:
            rows = db.execute("SELECT event_id, case_id, event_type, occurred_at, actor_id, actor_role, referral_id, referral_status, previous_hash, event_hash FROM events WHERE case_id=? ORDER BY rowid", (case_id,)).fetchall()
        return [dict(row) for row in rows]

    def verify_timeline(self, case_id: str) -> bool:
        events = self.timeline(case_id)
        previous = "0" * 64
        for item in events:
            if item["previous_hash"] != previous:
                return False
            payload = {key: item[key] for key in ("event_id", "case_id", "event_type", "occurred_at", "actor_id", "actor_role", "referral_id", "referral_status", "previous_hash")}
            if canonical_hash(payload) != item["event_hash"]:
                return False
            previous = item["event_hash"]
        return True
