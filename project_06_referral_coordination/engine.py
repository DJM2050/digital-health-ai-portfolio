"""Reconciliation ledger for synthetic referral events from separate facilities."""
import hashlib,json,sqlite3,uuid
from pathlib import Path
from datetime import datetime,timezone,date

class ReferralCoordinationError(ValueError):pass

STATUSES={"issued","acknowledged","received","counter_referral_sent","closed","cancelled"}
TRANSITIONS={"issued":{"acknowledged","cancelled"},"acknowledged":{"received","cancelled"},"received":{"counter_referral_sent","closed"},"counter_referral_sent":{"closed"},"closed":set(),"cancelled":set()}
ROLES={"hew","facility_worker","supervisor","integration_service"}
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def timestamp(v):
 try:d=datetime.fromisoformat(v.replace("Z","+00:00"))
 except (ValueError,AttributeError):raise ReferralCoordinationError("timestamp must be ISO-8601")
 if d.tzinfo is None:raise ReferralCoordinationError("timestamp must include timezone")
 return d

class ReferralCoordinator:
 def __init__(self,path="project06-referrals.sqlite3"):
  self.path=path;Path(path).parent.mkdir(parents=True,exist_ok=True)
  with self._db() as db:db.executescript("""
  CREATE TABLE IF NOT EXISTS referrals(referral_id TEXT PRIMARY KEY,external_referral_id TEXT NOT NULL,source_system TEXT NOT NULL,source_facility TEXT NOT NULL,destination_facility TEXT NOT NULL,created_at TEXT NOT NULL,due_at TEXT NOT NULL,status TEXT NOT NULL,version INTEGER NOT NULL,UNIQUE(source_system,external_referral_id));
  CREATE TABLE IF NOT EXISTS referral_events(event_id TEXT PRIMARY KEY,referral_id TEXT NOT NULL,event_type TEXT NOT NULL,actor_id TEXT NOT NULL,actor_role TEXT NOT NULL,source_system TEXT NOT NULL,occurred_at TEXT NOT NULL,event_key TEXT NOT NULL UNIQUE,previous_hash TEXT NOT NULL,event_hash TEXT NOT NULL,FOREIGN KEY(referral_id) REFERENCES referrals(referral_id));
  CREATE INDEX IF NOT EXISTS idx_referral_events ON referral_events(referral_id);
  """)
 def _db(self):
  db=sqlite3.connect(self.path,timeout=10,isolation_level=None);db.row_factory=sqlite3.Row;db.execute("PRAGMA foreign_keys=ON");db.execute("PRAGMA journal_mode=WAL");return db
 def register(self,external_referral_id,source_system,source_facility,destination_facility,created_at,due_at):
  for label,value in (("external_referral_id",external_referral_id),("source_system",source_system),("source_facility",source_facility),("destination_facility",destination_facility)):
   if not isinstance(value,str) or not value.strip() or len(value)>100:raise ReferralCoordinationError(f"{label} required")
  timestamp(created_at);timestamp(due_at)
  if source_facility==destination_facility:raise ReferralCoordinationError("source and destination facilities must differ")
  rid=str(uuid.uuid4())
  with self._db() as db:
   try:db.execute("INSERT INTO referrals VALUES(?,?,?,?,?,?,?,'issued',1)",(rid,external_referral_id,source_system,source_facility,destination_facility,created_at,due_at))
   except sqlite3.IntegrityError as exc:raise ReferralCoordinationError("external referral already registered") from exc
  return self.get(rid)
 def get(self,rid):
  with self._db() as db:r=db.execute("SELECT * FROM referrals WHERE referral_id=?",(rid,)).fetchone()
  return dict(r) if r else None
 def transition(self,referral_id,target,actor_id,actor_role,source_system,occurred_at,expected_version,event_key):
  timestamp(occurred_at)
  if target not in STATUSES:raise ReferralCoordinationError("unknown referral status")
  if actor_role not in ROLES or not actor_id or not source_system:raise ReferralCoordinationError("actor or source system invalid")
  with self._db() as db:
   db.execute("BEGIN IMMEDIATE")
   prior=db.execute("SELECT * FROM referral_events WHERE event_key=?",(event_key,)).fetchone()
   if prior:
    if (prior["referral_id"],prior["event_type"],prior["actor_id"],prior["actor_role"],prior["source_system"],prior["occurred_at"])!=(referral_id,target,actor_id,actor_role,source_system,occurred_at):db.rollback();raise ReferralCoordinationError("idempotency key reused for a different event")
    row=db.execute("SELECT * FROM referrals WHERE referral_id=?",(referral_id,)).fetchone();db.commit();return dict(row) if row else None
   row=db.execute("SELECT * FROM referrals WHERE referral_id=?",(referral_id,)).fetchone()
   if not row:db.rollback();return None
   if row["version"]!=expected_version:db.rollback();raise ReferralCoordinationError(f"stale version; current version is {row['version']}")
   if target not in TRANSITIONS[row["status"]]:db.rollback();raise ReferralCoordinationError(f"invalid transition {row['status']} -> {target}")
   # Destination facility acknowledges/receives; source facility sends/ closes after response.
   if target in {"acknowledged","received"} and source_system not in {row["destination_facility"],"integration-hub"}:db.rollback();raise ReferralCoordinationError("only destination facility or integration hub can acknowledge receipt")
   if target=="counter_referral_sent" and source_system!=row["destination_facility"]:db.rollback();raise ReferralCoordinationError("counter-referral must originate from destination facility")
   if target=="closed" and actor_role not in {"supervisor","integration_service"}:db.rollback();raise ReferralCoordinationError("only supervisor or integration service can close referral")
   last=db.execute("SELECT event_hash FROM referral_events WHERE referral_id=? ORDER BY rowid DESC LIMIT 1",(referral_id,)).fetchone();prev=last["event_hash"] if last else "0"*64;eid=str(uuid.uuid4())
   payload={"event_id":eid,"referral_id":referral_id,"event_type":target,"actor_id":actor_id,"actor_role":actor_role,"source_system":source_system,"occurred_at":occurred_at,"previous_hash":prev};h=digest(payload)
   db.execute("INSERT INTO referral_events VALUES(?,?,?,?,?,?,?,?,?,?)",(eid,referral_id,target,actor_id,actor_role,source_system,occurred_at,event_key,prev,h))
   db.execute("UPDATE referrals SET status=?,version=version+1 WHERE referral_id=?",(target,referral_id));updated=db.execute("SELECT * FROM referrals WHERE referral_id=?",(referral_id,)).fetchone();db.commit()
  return dict(updated)
 def events(self,rid):
  with self._db() as db:rows=db.execute("SELECT * FROM referral_events WHERE referral_id=? ORDER BY rowid",(rid,)).fetchall()
  return [dict(r) for r in rows]
 def verify(self,rid):
  prev="0"*64
  for row in self.events(rid):
   if row["previous_hash"]!=prev:return False
   p={k:row[k] for k in ("event_id","referral_id","event_type","actor_id","actor_role","source_system","occurred_at","previous_hash")}
   if digest(p)!=row["event_hash"]:return False
   prev=row["event_hash"]
  return True
 def reconciliation(self):
  with self._db() as db:rows=db.execute("SELECT r.referral_id,r.external_referral_id,r.source_system,r.source_facility,r.destination_facility,r.status,r.version,COUNT(e.event_id) event_count FROM referrals r LEFT JOIN referral_events e USING(referral_id) GROUP BY r.referral_id ORDER BY r.created_at").fetchall()
  return [dict(r) for r in rows]
 def overdue(self,as_of):
  timestamp(as_of)
  with self._db() as db:rows=db.execute("SELECT * FROM referrals WHERE due_at<? AND status NOT IN ('closed','cancelled') ORDER BY due_at",(as_of,)).fetchall()
  return [dict(r) for r in rows]
