"""Versioned synthetic eCHIS-style event envelope and idempotent adapter."""
from __future__ import annotations
from datetime import datetime
import hashlib
import json

CONTRACT_VERSION="portfolio.mock.v1"
EVENT_TYPES={"household_visit","referral","service_contact","stock_movement"}
REQUIRED={"event_id","contract_version","event_type","occurred_at","source_system","idempotency_key","data"}

def validate_event(payload:dict)->list[str]:
    errors=[]
    missing=REQUIRED-set(payload)
    extra=set(payload)-REQUIRED
    if missing:errors.append(f"missing fields: {sorted(missing)}")
    if extra:errors.append(f"unsupported fields: {sorted(extra)}")
    if payload.get("contract_version")!=CONTRACT_VERSION:errors.append("unsupported portfolio mock contract version")
    if payload.get("event_type") not in EVENT_TYPES:errors.append("unsupported event_type")
    for key in ("event_id","source_system","idempotency_key"):
        if not isinstance(payload.get(key),str) or not payload.get(key,"").strip():errors.append(f"{key} is required")
    try:datetime.fromisoformat(payload.get("occurred_at","").replace("Z","+00:00"))
    except (TypeError,ValueError):errors.append("occurred_at must be ISO-8601")
    if not isinstance(payload.get("data"),dict):errors.append("data must be an object")
    return errors

class InMemoryEventStore:
    def __init__(self):
        self._events={};self._keys={}
    def ingest(self,payload:dict)->dict:
        errors=validate_event(payload)
        if errors:return {"status":"rejected","errors":errors}
        key=payload["idempotency_key"]
        digest=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":")).encode()).hexdigest()
        existing=self._keys.get(key)
        if existing:
            if existing["digest"]==digest:return {"status":"replayed","event_id":existing["event_id"]}
            return {"status":"conflict","reason":"idempotency_key_reused_with_changed_payload"}
        self._keys[key]={"digest":digest,"event_id":payload["event_id"]}
        self._events[payload["event_id"]]=dict(payload)
        return {"status":"accepted","event_id":payload["event_id"],"contract_version":CONTRACT_VERSION}
    def count(self)->int:return len(self._events)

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
