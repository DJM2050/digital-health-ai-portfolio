"""Versioned synthetic eCHIS-style event envelope and durable idempotent adapter.

The SQLite store is a local portfolio lab. It is not encrypted or approved for
patient data and must not be used as a production eCHIS integration database.
"""
from __future__ import annotations
from datetime import datetime
import hashlib
import json
import sqlite3
import threading
from pathlib import Path

CONTRACT_VERSION="portfolio.mock.v1"
EVENT_TYPES={"household_visit","referral","service_contact","stock_movement"}
MAX_EVENT_BYTES=1024*1024
REQUIRED={"event_id","contract_version","event_type","occurred_at","source_system","idempotency_key","data"}

def validate_event(payload:dict)->list[str]:
    errors=[]
    if not isinstance(payload,dict):
        return ["event must be a JSON object"]
    missing=REQUIRED-set(payload)
    extra=set(payload)-REQUIRED
    if missing:errors.append(f"missing fields: {sorted(missing)}")
    if extra:errors.append(f"unsupported fields: {sorted(extra)}")
    if payload.get("contract_version")!=CONTRACT_VERSION:errors.append("unsupported portfolio mock contract version")
    event_type=payload.get("event_type")
    if not isinstance(event_type,str) or event_type not in EVENT_TYPES:errors.append("unsupported event_type")
    for key in ("event_id","source_system","idempotency_key"):
        value=payload.get(key)
        if not isinstance(value,str) or not value.strip():errors.append(f"{key} is required")
        elif len(value)>256:errors.append(f"{key} exceeds 256 characters")
    try:
        occurred=datetime.fromisoformat(payload.get("occurred_at","").replace("Z","+00:00"))
        if occurred.tzinfo is None or occurred.utcoffset() is None:
            errors.append("occurred_at must include a timezone offset")
    except (TypeError,ValueError,AttributeError):
        errors.append("occurred_at must be timezone-aware ISO-8601")
    if not isinstance(payload.get("data"),dict):errors.append("data must be an object")
    try:
        encoded=json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False)
        if len(encoded.encode("utf-8"))>MAX_EVENT_BYTES:
            errors.append(f"event exceeds {MAX_EVENT_BYTES} byte limit")
    except (TypeError,ValueError):
        errors.append("event must contain JSON-serializable values")
    return errors

def payload_digest(payload:dict)->str:
    canonical=json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

class SQLiteEventStore:
    """Durable idempotency store with unique event and idempotency constraints."""
    def __init__(self,database_path:str=":memory:"):
        self.database_path=database_path if database_path==":memory:" else str(Path(database_path).expanduser())
        if self.database_path!=":memory:":
            Path(self.database_path).resolve().parent.mkdir(parents=True,exist_ok=True)
        self._db=sqlite3.connect(self.database_path,timeout=10,check_same_thread=False)
        self._db.execute("PRAGMA foreign_keys=ON")
        if self.database_path!=":memory:":
            self._db.execute("PRAGMA journal_mode=WAL")
            self._db.execute("PRAGMA synchronous=FULL")
        self._db.execute("""CREATE TABLE IF NOT EXISTS received_events(
            event_id TEXT PRIMARY KEY,
            idempotency_key TEXT NOT NULL UNIQUE,
            payload_sha256 TEXT NOT NULL,
            contract_version TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            received_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
        )""")
        self._db.commit()
        self._lock=threading.RLock()

    def ingest(self,payload:dict)->dict:
        errors=validate_event(payload)
        if errors:return {"status":"rejected","errors":errors}
        key=payload["idempotency_key"]
        event_id=payload["event_id"]
        digest=payload_digest(payload)
        encoded=json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False)
        with self._lock:
            existing=self._db.execute(
                "SELECT event_id,payload_sha256 FROM received_events WHERE idempotency_key=?",
                (key,)).fetchone()
            if existing:
                if existing[1]==digest:
                    return {"status":"replayed","event_id":existing[0],"durable":True}
                return {"status":"conflict","reason":"idempotency_key_reused_with_changed_payload"}
            duplicate_id=self._db.execute(
                "SELECT idempotency_key,payload_sha256 FROM received_events WHERE event_id=?",
                (event_id,)).fetchone()
            if duplicate_id:
                return {"status":"conflict","reason":"event_id_already_exists"}
            try:
                with self._db:
                    self._db.execute(
                        "INSERT INTO received_events(event_id,idempotency_key,payload_sha256,contract_version,payload_json) VALUES(?,?,?,?,?)",
                        (event_id,key,digest,payload["contract_version"],encoded))
            except sqlite3.IntegrityError:
                # A second process may have inserted the unique key after the read.
                raced=self._db.execute(
                    "SELECT event_id,payload_sha256 FROM received_events WHERE idempotency_key=?",
                    (key,)).fetchone()
                if raced and raced[1]==digest:
                    return {"status":"replayed","event_id":raced[0],"durable":True}
                return {"status":"conflict","reason":"event_id_or_idempotency_key_already_exists"}
        return {"status":"accepted","event_id":event_id,
                "contract_version":CONTRACT_VERSION,"durable":self.database_path!=":memory:"}

    def count(self)->int:
        with self._lock:
            return int(self._db.execute("SELECT COUNT(*) FROM received_events").fetchone()[0])

    def get_by_id(self,event_id:str)->dict|None:
        with self._lock:
            row=self._db.execute(
                "SELECT payload_json FROM received_events WHERE event_id=?",(event_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def close(self)->None:
        with self._lock:self._db.close()

# Backwards-compatible name retained for existing callers. Tests can use ":memory:".
InMemoryEventStore=SQLiteEventStore

def to_fhir_parameters(payload:dict)->dict:
    errors=validate_event(payload)
    if errors:raise ValueError("; ".join(errors))
    # Generic envelope transport only; this is not an official eCHIS or FHIR profile mapping.
    return {"resourceType":"Parameters","parameter":[
      {"name":"eventId","valueString":payload["event_id"]},
      {"name":"eventType","valueString":payload["event_type"]},
      {"name":"sourceSystem","valueString":payload["source_system"]},
      {"name":"contractVersion","valueString":payload["contract_version"]},
      {"name":"occurredAt","valueString":payload["occurred_at"]}]}
