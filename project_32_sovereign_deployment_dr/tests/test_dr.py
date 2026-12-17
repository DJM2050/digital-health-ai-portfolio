import sqlite3,pytest
from project_32_sovereign_deployment_dr.dr import backup_sqlite,verify_sqlite
def test_backup_restore_integrity(tmp_path):
 src=tmp_path/"a.db";dst=tmp_path/"b.db"
 with sqlite3.connect(src) as db:db.execute("create table events(id integer primary key)");db.execute("insert into events values(1)")
 b=backup_sqlite(src,dst);v=verify_sqlite(dst);assert b["sha256"]==v["sha256"] and v["integrity"]=="ok"
def test_missing_source_fails(tmp_path):
 with pytest.raises(FileNotFoundError):backup_sqlite(tmp_path/"missing",tmp_path/"b")

def test_restore_to_separate_target(tmp_path):
 from project_32_sovereign_deployment_dr.dr import restore_sqlite
 src=tmp_path/"source.db";backup=tmp_path/"backup.db";restored=tmp_path/"restored.db"
 with sqlite3.connect(src) as db:db.execute("create table events(id integer primary key)");db.execute("insert into events values(7)")
 backup_sqlite(src,backup);result=restore_sqlite(backup,restored)
 assert result["integrity"]=="ok" and verify_sqlite(restored)["integrity"]=="ok"
