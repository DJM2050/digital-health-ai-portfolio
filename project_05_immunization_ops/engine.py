"""Operational session and missed-visit tracking; schedule content is externally approved/configured."""
import json,sqlite3,uuid
from pathlib import Path
from datetime import datetime,timezone,date

class ImmunizationOpsError(ValueError):pass

class ImmunizationOps:
 def __init__(self,database_path="project05-immunization.sqlite3"):
  self.path=database_path;Path(database_path).parent.mkdir(parents=True,exist_ok=True)
  with self._db() as db:db.executescript("""
  CREATE TABLE IF NOT EXISTS profiles(profile_id TEXT PRIMARY KEY,profile_code TEXT NOT NULL,version INTEGER NOT NULL,source_reference TEXT NOT NULL,approved_by TEXT NOT NULL,effective_from TEXT NOT NULL,event_codes TEXT NOT NULL,UNIQUE(profile_code,version));
  CREATE TABLE IF NOT EXISTS sessions(session_id TEXT PRIMARY KEY,profile_id TEXT NOT NULL,facility_code TEXT NOT NULL,session_date TEXT NOT NULL,capacity INTEGER NOT NULL,status TEXT NOT NULL,FOREIGN KEY(profile_id) REFERENCES profiles(profile_id));
  CREATE TABLE IF NOT EXISTS appointments(appointment_id TEXT PRIMARY KEY,session_id TEXT NOT NULL,synthetic_subject_id TEXT NOT NULL,event_code TEXT NOT NULL,due_date TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL,UNIQUE(session_id,synthetic_subject_id,event_code),FOREIGN KEY(session_id) REFERENCES sessions(session_id));
  """)
 def _db(self):
  db=sqlite3.connect(self.path,timeout=10,isolation_level=None);db.row_factory=sqlite3.Row;db.execute("PRAGMA foreign_keys=ON");db.execute("PRAGMA journal_mode=WAL");return db
 @staticmethod
 def _date(value,label):
  try:return date.fromisoformat(value)
  except (ValueError,TypeError):raise ImmunizationOpsError(f"{label} must be YYYY-MM-DD")
 def register_profile(self,profile_code,version,source_reference,approved_by,effective_from,event_codes):
  if not profile_code or len(profile_code)>64 or version<1:raise ImmunizationOpsError("profile code and positive version are required")
  if not source_reference.strip() or not approved_by.strip():raise ImmunizationOpsError("approved source reference and approver are mandatory")
  self._date(effective_from,"effective_from")
  if not isinstance(event_codes,list) or not event_codes or len(set(event_codes))!=len(event_codes) or any(not isinstance(x,str) or not x.strip() or len(x)>64 for x in event_codes):raise ImmunizationOpsError("event_codes must be a non-empty unique list of codes")
  pid=str(uuid.uuid4())
  try:
   with self._db() as db:db.execute("INSERT INTO profiles VALUES(?,?,?,?,?,?,?)",(pid,profile_code,version,source_reference,approved_by,effective_from,json.dumps(event_codes)))
  except sqlite3.IntegrityError as exc:raise ImmunizationOpsError("profile version already exists") from exc
  return self.get_profile(pid)
 def get_profile(self,pid):
  with self._db() as db:r=db.execute("SELECT * FROM profiles WHERE profile_id=?",(pid,)).fetchone()
  if not r:return None
  out=dict(r);out["event_codes"]=json.loads(out["event_codes"]);return out
 def create_session(self,profile_id,facility_code,session_date,capacity):
  profile=self.get_profile(profile_id)
  if not profile:raise ImmunizationOpsError("approved schedule profile not found")
  day=self._date(session_date,"session_date")
  if day<self._date(profile["effective_from"],"effective_from"):raise ImmunizationOpsError("schedule profile is not yet effective")
  if not facility_code or len(facility_code)>32 or not isinstance(capacity,int) or capacity<1:raise ImmunizationOpsError("facility and positive capacity required")
  sid=str(uuid.uuid4())
  with self._db() as db:db.execute("INSERT INTO sessions VALUES(?,?,?,?,?,'planned')",(sid,profile_id,facility_code,session_date,capacity))
  return self.get_session(sid)
 def get_session(self,sid):
  with self._db() as db:r=db.execute("SELECT * FROM sessions WHERE session_id=?",(sid,)).fetchone()
  return dict(r) if r else None
 def book(self,session_id,synthetic_subject_id,event_code,due_date):
  session=self.get_session(session_id)
  if not session:raise ImmunizationOpsError("session not found")
  if not synthetic_subject_id.startswith("SYN-IMM-") or len(synthetic_subject_id)>64:raise ImmunizationOpsError("subject identifier must use SYN-IMM- synthetic prefix")
  self._date(due_date,"due_date")
  profile=self.get_profile(session["profile_id"])
  if event_code not in profile["event_codes"]:raise ImmunizationOpsError("event code is not in the selected approved profile")
  with self._db() as db:
   count=db.execute("SELECT COUNT(*) n FROM appointments WHERE session_id=? AND status!='cancelled'",(session_id,)).fetchone()["n"]
   if count>=session["capacity"]:raise ImmunizationOpsError("session capacity reached")
   aid=str(uuid.uuid4())
   try:db.execute("INSERT INTO appointments VALUES(?,?,?,?,?,'scheduled',?)",(aid,session_id,synthetic_subject_id,event_code,due_date,datetime.now(timezone.utc).isoformat()))
   except sqlite3.IntegrityError as exc:raise ImmunizationOpsError("duplicate appointment for this subject and event") from exc
   db.execute("UPDATE sessions SET status='scheduled' WHERE session_id=?",(session_id,))
   r=db.execute("SELECT * FROM appointments WHERE appointment_id=?",(aid,)).fetchone()
  return dict(r)
 def attendance(self,appointment_id,status):
  if status not in {"attended","missed","cancelled"}:raise ImmunizationOpsError("attendance status must be attended, missed or cancelled")
  with self._db() as db:
   r=db.execute("SELECT * FROM appointments WHERE appointment_id=?",(appointment_id,)).fetchone()
   if not r:return None
   if r["status"]!="scheduled":raise ImmunizationOpsError("attendance is already finalized")
   db.execute("UPDATE appointments SET status=? WHERE appointment_id=?",(status,appointment_id))
   updated=db.execute("SELECT * FROM appointments WHERE appointment_id=?",(appointment_id,)).fetchone()
  return dict(updated)
 def missed_workqueue(self,as_of):
  self._date(as_of,"as_of")
  with self._db() as db:rows=db.execute("SELECT a.appointment_id,a.synthetic_subject_id,a.event_code,a.due_date,a.status,s.facility_code,s.session_date FROM appointments a JOIN sessions s USING(session_id) WHERE a.status='missed' AND a.due_date<=? ORDER BY a.due_date",(as_of,)).fetchall()
  return [dict(r) for r in rows]
 def indicators(self):
  with self._db() as db:
   s=db.execute("SELECT COUNT(*) sessions,COALESCE(SUM(capacity),0) capacity FROM sessions").fetchone()
   a=db.execute("SELECT COUNT(*) booked,SUM(CASE WHEN status='attended' THEN 1 ELSE 0 END) attended,SUM(CASE WHEN status='missed' THEN 1 ELSE 0 END) missed,SUM(CASE WHEN status='cancelled' THEN 1 ELSE 0 END) cancelled FROM appointments").fetchone()
  return {**dict(s),**{k:(v or 0) for k,v in dict(a).items()},"data_mode":"synthetic-only"}
