"""Child-health case coordination; escalation is human-entered, never inferred."""
from __future__ import annotations
import hashlib, json, sqlite3, uuid
from datetime import datetime, timezone
from pathlib import Path

class ChildWorkflowError(ValueError):
    pass

STATUSES={"open","escalation_requested","handed_off","follow_up_due","closed"}
TRANSITIONS={
 "open":{"escalation_requested","follow_up_due","closed"},
 "escalation_requested":{"handed_off","follow_up_due"},
 "handed_off":{"follow_up_due","closed"},
 "follow_up_due":{"closed","escalation_requested"},
 "closed":set(),
}
EVENTS={"contact_recorded","assessment_recorded","escalation_requested","facility_handoff_recorded","follow_up_scheduled","follow_up_completed","case_closed"}
ROLES={"hew","facility_worker","supervisor","system"}

def now(): return datetime.now(timezone.utc).isoformat()
def digest(obj): return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()

class ChildHealthWorkflow:
 def __init__(self,database_path="project04-child-health.sqlite3"):
  self.database_path=database_path; Path(database_path).parent.mkdir(parents=True,exist_ok=True)
  with self._db() as db:
   db.executescript("""
   CREATE TABLE IF NOT EXISTS child_cases(case_id TEXT PRIMARY KEY,synthetic_subject_id TEXT NOT NULL,facility_code TEXT NOT NULL,status TEXT NOT NULL,version INTEGER NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
   CREATE TABLE IF NOT EXISTS child_events(event_id TEXT PRIMARY KEY,case_id TEXT NOT NULL,event_type TEXT NOT NULL,actor_id TEXT NOT NULL,actor_role TEXT NOT NULL,occurred_at TEXT NOT NULL,reference_code TEXT,event_key TEXT NOT NULL UNIQUE,previous_hash TEXT NOT NULL,event_hash TEXT NOT NULL,FOREIGN KEY(case_id) REFERENCES child_cases(case_id));
   CREATE INDEX IF NOT EXISTS idx_child_events_case ON child_events(case_id);
   """)
 def _db(self):
  db=sqlite3.connect(self.database_path,timeout=10,isolation_level=None); db.row_factory=sqlite3.Row; db.execute("PRAGMA foreign_keys=ON"); db.execute("PRAGMA journal_mode=WAL"); return db
 def create_case(self,synthetic_subject_id,facility_code):
  if not isinstance(synthetic_subject_id,str) or not synthetic_subject_id.startswith("SYN-CH-") or len(synthetic_subject_id)>64: raise ChildWorkflowError("subject identifier must use SYN-CH- synthetic prefix")
  if not isinstance(facility_code,str) or not facility_code.strip() or len(facility_code)>32: raise ChildWorkflowError("facility_code is required")
  cid=str(uuid.uuid4()); stamp=now()
  with self._db() as db: db.execute("INSERT INTO child_cases VALUES(?,?,?,'open',1,?,?)",(cid,synthetic_subject_id,facility_code,stamp,stamp))
  return self.get_case(cid)
 def get_case(self,case_id):
  with self._db() as db: row=db.execute("SELECT * FROM child_cases WHERE case_id=?",(case_id,)).fetchone()
  return dict(row) if row else None
 def _append(self,db,case_id,event_type,actor_id,actor_role,occurred_at,event_key,reference_code):
  if event_type not in EVENTS: raise ChildWorkflowError("unsupported child-health workflow event")
  if actor_role not in ROLES or not actor_id or len(actor_id)>128: raise ChildWorkflowError("actor identity or role is invalid")
  try: parsed=datetime.fromisoformat(occurred_at.replace("Z","+00:00"))
  except (ValueError,AttributeError): raise ChildWorkflowError("occurred_at must be ISO-8601")
  if parsed.tzinfo is None: raise ChildWorkflowError("occurred_at must include timezone")
  if not event_key or len(event_key)>128: raise ChildWorkflowError("stable idempotency key required")
  prior=db.execute("SELECT * FROM child_events WHERE event_key=?",(event_key,)).fetchone()
  if prior:
   req=(case_id,event_type,actor_id,actor_role,occurred_at,reference_code)
   old=tuple(prior[k] for k in ("case_id","event_type","actor_id","actor_role","occurred_at","reference_code"))
   if req!=old: raise ChildWorkflowError("idempotency key reused for a different event")
   return dict(prior)
  last=db.execute("SELECT event_hash FROM child_events WHERE case_id=? ORDER BY rowid DESC LIMIT 1",(case_id,)).fetchone()
  prev=last["event_hash"] if last else "0"*64; eid=str(uuid.uuid4())
  payload={"event_id":eid,"case_id":case_id,"event_type":event_type,"actor_id":actor_id,"actor_role":actor_role,"occurred_at":occurred_at,"reference_code":reference_code,"previous_hash":prev}
  h=digest(payload)
  db.execute("INSERT INTO child_events VALUES(?,?,?,?,?,?,?,?,?,?)",(eid,case_id,event_type,actor_id,actor_role,occurred_at,reference_code,event_key,prev,h))
  return {"event_id":eid,"event_hash":h}
 def transition(self,case_id,target,actor_id,actor_role,expected_version,occurred_at,event_key,reference_code=None):
  event_map={"escalation_requested":"escalation_requested","handed_off":"facility_handoff_recorded","follow_up_due":"follow_up_scheduled","closed":"case_closed"}
  if target not in event_map: raise ChildWorkflowError("invalid target status")
  allowed={"escalation_requested":{"hew","facility_worker","supervisor"},"handed_off":{"facility_worker","supervisor"},"follow_up_due":{"hew","facility_worker","supervisor"},"closed":{"supervisor","facility_worker"}}
  with self._db() as db:
   db.execute("BEGIN IMMEDIATE")
   prior=db.execute("SELECT * FROM child_events WHERE event_key=?",(event_key,)).fetchone()
   if prior:
    if (prior["case_id"],prior["event_type"],prior["actor_id"],prior["actor_role"],prior["occurred_at"],prior["reference_code"]) != (case_id,event_map[target],actor_id,actor_role,occurred_at,reference_code):
     db.rollback(); raise ChildWorkflowError("idempotency key reused for a different transition")
    row=db.execute("SELECT * FROM child_cases WHERE case_id=?",(case_id,)).fetchone(); db.commit(); return dict(row) if row else None
   row=db.execute("SELECT * FROM child_cases WHERE case_id=?",(case_id,)).fetchone()
   if not row: db.rollback(); return None
   if row["version"]!=expected_version: db.rollback(); raise ChildWorkflowError(f"stale version; current version is {row['version']}")
   if target not in TRANSITIONS[row["status"]]: db.rollback(); raise ChildWorkflowError(f"transition {row['status']} -> {target} is not allowed")
   if actor_role not in allowed[target]: db.rollback(); raise ChildWorkflowError("actor role cannot perform this transition")
   self._append(db,case_id,event_map[target],actor_id,actor_role,occurred_at,event_key,reference_code)
   db.execute("UPDATE child_cases SET status=?,version=version+1,updated_at=? WHERE case_id=?",(target,now(),case_id))
   updated=db.execute("SELECT * FROM child_cases WHERE case_id=?",(case_id,)).fetchone(); db.commit()
  return dict(updated)
 def record_event(self,case_id,event_type,actor_id,actor_role,occurred_at,event_key,reference_code=None):
  with self._db() as db:
   db.execute("BEGIN IMMEDIATE")
   if not db.execute("SELECT 1 FROM child_cases WHERE case_id=?",(case_id,)).fetchone(): db.rollback(); raise ChildWorkflowError("case not found")
   result=self._append(db,case_id,event_type,actor_id,actor_role,occurred_at,event_key,reference_code); db.commit(); return {"event_id":result["event_id"],"event_hash":result["event_hash"]}
 def timeline(self,case_id):
  with self._db() as db: rows=db.execute("SELECT * FROM child_events WHERE case_id=? ORDER BY rowid",(case_id,)).fetchall()
  return [dict(r) for r in rows]
 def verify(self,case_id):
  prev="0"*64
  for row in self.timeline(case_id):
   if row["previous_hash"]!=prev:return False
   payload={k:row[k] for k in ("event_id","case_id","event_type","actor_id","actor_role","occurred_at","reference_code","previous_hash")}
   if digest(payload)!=row["event_hash"]:return False
   prev=row["event_hash"]
  return True
