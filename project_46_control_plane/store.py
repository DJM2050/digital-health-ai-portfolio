import json, sqlite3, hashlib
from datetime import datetime, timezone
from pathlib import Path

class OperationsStore:
    def __init__(self,db_path=":memory:"):
        self.uri=False
        self._anchor=None
        if db_path==":memory:":
            self.db_path=f"file:project46-{id(self)}?mode=memory&cache=shared"
            self.uri=True
            self._anchor=sqlite3.connect(self.db_path,uri=True,check_same_thread=False)
        else:
            self.db_path=db_path
            Path(db_path).parent.mkdir(parents=True,exist_ok=True)
        with self.connect() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS incidents(incident_id TEXT PRIMARY KEY,fingerprint TEXT NOT NULL,service TEXT NOT NULL,severity TEXT NOT NULL,signals_json TEXT NOT NULL,summary TEXT NOT NULL,status TEXT NOT NULL CHECK(status IN ('open','acknowledged','resolved')),occurrence_count INTEGER NOT NULL DEFAULT 1,version INTEGER NOT NULL DEFAULT 1,first_seen TEXT NOT NULL,last_seen TEXT NOT NULL,owner TEXT,resolution_note TEXT);
            CREATE INDEX IF NOT EXISTS idx_incidents_status ON incidents(status,last_seen);
            CREATE TABLE IF NOT EXISTS audit(audit_id INTEGER PRIMARY KEY AUTOINCREMENT,incident_id TEXT NOT NULL,action TEXT NOT NULL,actor TEXT NOT NULL,from_status TEXT,to_status TEXT,note TEXT,created_at TEXT NOT NULL,FOREIGN KEY(incident_id) REFERENCES incidents(incident_id));
            CREATE TABLE IF NOT EXISTS telemetry_batches(batch_id TEXT PRIMARY KEY,event_count INTEGER NOT NULL,received_at TEXT NOT NULL);
            """)
    def connect(self):
        c=sqlite3.connect(self.db_path,timeout=10,uri=self.uri); c.row_factory=sqlite3.Row; c.execute("PRAGMA foreign_keys=ON"); return c
    @staticmethod
    def now(): return datetime.now(timezone.utc).isoformat()
    @staticmethod
    def fingerprint(item):
        raw=json.dumps([item["service"],sorted(item["signals"])],separators=(",",":"))
        return hashlib.sha256(raw.encode()).hexdigest()
    def ingest(self,batch_id,report):
        now=self.now(); created=[]; updated=[]
        with self.connect() as c:
            if c.execute("SELECT 1 FROM telemetry_batches WHERE batch_id=?",(batch_id,)).fetchone():
                return {"batch_replayed":True,"created":0,"updated":0,"incident_count":self.count_active()}
            c.execute("INSERT INTO telemetry_batches VALUES (?,?,?)",(batch_id,report["event_count"],now))
            for item in report["incidents"]:
                fp=self.fingerprint(item)
                active=c.execute("SELECT * FROM incidents WHERE fingerprint=? AND status!='resolved' ORDER BY last_seen DESC LIMIT 1",(fp,)).fetchone()
                if active:
                    c.execute("UPDATE incidents SET occurrence_count=occurrence_count+1,last_seen=?,severity=?,signals_json=?,summary=?,version=version+1 WHERE incident_id=?",(now,item["severity"],json.dumps(item["signals"]),item["summary"],active["incident_id"]))
                    updated.append(active["incident_id"])
                else:
                    iid="INC-"+fp[:12].upper()
                    if c.execute("SELECT 1 FROM incidents WHERE incident_id=?",(iid,)).fetchone(): iid+="-"+now.replace(":","").replace("-","")[-12:]
                    c.execute("INSERT INTO incidents(incident_id,fingerprint,service,severity,signals_json,summary,status,first_seen,last_seen) VALUES (?,?,?,?,?,?,'open',?,?)",(iid,fp,item["service"],item["severity"],json.dumps(item["signals"]),item["summary"],now,now))
                    c.execute("INSERT INTO audit(incident_id,action,actor,from_status,to_status,note,created_at) VALUES (?,?,?,?,?,?,?)",(iid,"created","telemetry-ingest",None,"open","Created from telemetry assessment.",now)); created.append(iid)
        return {"batch_replayed":False,"created":len(created),"updated":len(updated),"created_ids":created,"updated_ids":updated,"incident_count":self.count_active()}
    def count_active(self):
        with self.connect() as c: return c.execute("SELECT COUNT(*) FROM incidents WHERE status!='resolved'").fetchone()[0]
    @staticmethod
    def row(r):
        d=dict(r); d["signals"]=json.loads(d.pop("signals_json")); return d
    def list_incidents(self,status=None):
        with self.connect() as c:
            rows=c.execute("SELECT * FROM incidents WHERE status=? ORDER BY last_seen DESC",(status,)).fetchall() if status else c.execute("SELECT * FROM incidents ORDER BY last_seen DESC").fetchall()
        return [self.row(r) for r in rows]
    def transition(self,iid,action,actor,expected_version,note=None,owner=None):
        allowed={"acknowledge":("open","acknowledged"),"resolve":("acknowledged","resolved")}
        if action not in allowed: raise ValueError("action must be acknowledge or resolve")
        with self.connect() as c:
            row=c.execute("SELECT * FROM incidents WHERE incident_id=?",(iid,)).fetchone()
            if not row: raise KeyError("incident not found")
            if row["version"]!=expected_version: raise RuntimeError("version conflict; refresh incident")
            source,target=allowed[action]
            if row["status"]!=source: raise ValueError("invalid transition from "+row["status"])
            if action=="resolve" and not(note and note.strip()): raise ValueError("resolution note is required")
            now=self.now()
            c.execute("UPDATE incidents SET status=?,version=version+1,owner=COALESCE(?,owner),resolution_note=?,last_seen=? WHERE incident_id=?",(target,owner,note if action=="resolve" else row["resolution_note"],now,iid))
            c.execute("INSERT INTO audit(incident_id,action,actor,from_status,to_status,note,created_at) VALUES (?,?,?,?,?,?,?)",(iid,action,actor,row["status"],target,note,now))
            return self.row(c.execute("SELECT * FROM incidents WHERE incident_id=?",(iid,)).fetchone())
    def audit_for(self,iid):
        with self.connect() as c: rows=c.execute("SELECT * FROM audit WHERE incident_id=? ORDER BY audit_id",(iid,)).fetchall()
        return [dict(r) for r in rows]
    def metrics(self):
        with self.connect() as c:
            rows=c.execute("SELECT status,COUNT(*) n FROM incidents GROUP BY status").fetchall()
            batches=c.execute("SELECT COUNT(*) FROM telemetry_batches").fetchone()[0]
        counts={r["status"]:r["n"] for r in rows}
        return {"open":counts.get("open",0),"acknowledged":counts.get("acknowledged",0),"resolved":counts.get("resolved",0),"telemetry_batches":batches,"automated_remediation_authorized":False}
