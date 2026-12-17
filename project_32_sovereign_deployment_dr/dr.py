"""SQLite backup/restore verification for local synthetic service state."""
import hashlib,sqlite3
from pathlib import Path
def backup_sqlite(source,destination):
 src,dst=Path(source),Path(destination)
 if not src.exists():raise FileNotFoundError(src)
 dst.parent.mkdir(parents=True,exist_ok=True)
 with sqlite3.connect(src) as s,sqlite3.connect(dst) as d:s.backup(d)
 digest=hashlib.sha256(dst.read_bytes()).hexdigest()
 return {"backup_path":str(dst),"sha256":digest,"size_bytes":dst.stat().st_size}
def verify_sqlite(path):
 p=Path(path)
 with sqlite3.connect(p) as db:
  result=db.execute("PRAGMA integrity_check").fetchone()[0]
  tables=[x[0] for x in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
 if result!="ok":raise ValueError("SQLite integrity check failed")
 return {"integrity":"ok","tables":tables,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}

def restore_sqlite(backup_path,destination):
    backup,dst=Path(backup_path),Path(destination)
    if not backup.exists():raise FileNotFoundError(backup)
    expected=hashlib.sha256(backup.read_bytes()).hexdigest()
    dst.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(backup) as source,sqlite3.connect(dst) as target:
        source.backup(target)
    actual=hashlib.sha256(dst.read_bytes()).hexdigest()
    if actual!=expected:raise ValueError("restored database checksum mismatch")
    integrity=verify_sqlite(dst)
    return {"restore_path":str(dst),"sha256":actual,"integrity":integrity["integrity"]}
