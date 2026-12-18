import json
import tarfile
import pytest
from project_61_sovereign_ai_eaii_moh.bundle import build_bundle,verify_bundle

def manifest(path,entries):
    path.write_text(json.dumps({"schema":"sovereign-ai-bundle.v1","bundle_id":"synthetic-lab-001",
      "release":"0.1.0","files":entries},indent=2),encoding="utf-8")

def entry(source,destination=None,classification="source_code",license_status="repository_license"):
    return {"source":source,"destination":destination or source,"data_classification":classification,
      "licence_status":license_status,"purpose":"synthetic deployment fixture"}

def test_build_and_verify_offline_bundle(tmp_path):
    root=tmp_path/"source";root.mkdir()
    (root/"runbook.md").write_text("# Synthetic runbook");(root/"config.json").write_text('{"mode":"local"}')
    mf=tmp_path/"bundle.json";manifest(mf,[entry("runbook.md",classification="documentation",license_status="original"),
      entry("config.json",classification="configuration",license_status="original")])
    bundle=tmp_path/"lab.tar.gz";result=build_bundle(str(root),str(mf),str(bundle))
    verified=verify_bundle(str(bundle))
    assert result["file_count"]==2 and result["signed"] is False
    assert verified["valid"] and verified["file_count"]==2

def test_bundle_rejects_secrets_and_database_files(tmp_path):
    root=tmp_path/"source";root.mkdir();(root/".env").write_text("ACCESS_TOKEN=not-for-bundle")
    mf=tmp_path/"bundle.json";manifest(mf,[entry(".env",classification="configuration",license_status="original")])
    with pytest.raises(PermissionError):build_bundle(str(root),str(mf),str(tmp_path/"x.tar.gz"))
    (root/"demo.sqlite3").write_bytes(b"synthetic database")
    manifest(mf,[entry("demo.sqlite3",classification="synthetic",license_status="approved")])
    with pytest.raises(PermissionError):build_bundle(str(root),str(mf),str(tmp_path/"y.tar.gz"))

def test_bundle_rejects_path_escape_symlink_and_duplicate_destination(tmp_path):
    root=tmp_path/"source";root.mkdir();outside=tmp_path/"outside.txt";outside.write_text("outside")
    (root/"link.txt").symlink_to(outside);mf=tmp_path/"bundle.json"
    manifest(mf,[entry("link.txt")])
    with pytest.raises(ValueError):build_bundle(str(root),str(mf),str(tmp_path/"x.tar.gz"))
    manifest(mf,[entry("../outside.txt")])
    with pytest.raises(ValueError):build_bundle(str(root),str(mf),str(tmp_path/"y.tar.gz"))
    (root/"a.txt").write_text("a");(root/"b.txt").write_text("b")
    manifest(mf,[entry("a.txt","same.txt"),entry("b.txt","same.txt")])
    with pytest.raises(ValueError,match="duplicate bundle destination"):build_bundle(str(root),str(mf),str(tmp_path/"z.tar.gz"))

def test_bundle_checks_model_redistribution_rights_and_digest(tmp_path):
    root=tmp_path/"source";root.mkdir();(root/"weights.bin").write_bytes(b"model")
    mf=tmp_path/"bundle.json";manifest(mf,[entry("weights.bin",classification="model_artifact",license_status="unknown")])
    with pytest.raises(PermissionError):build_bundle(str(root),str(mf),str(tmp_path/"x.tar.gz"))
    manifest(mf,[{**entry("weights.bin",classification="model_artifact",license_status="approved"),"sha256":"0"*64}])
    with pytest.raises(ValueError,match="checksum"):build_bundle(str(root),str(mf),str(tmp_path/"y.tar.gz"))

def test_archive_tampering_and_unmanifested_files_are_detected(tmp_path):
    root=tmp_path/"source";root.mkdir();(root/"runbook.md").write_text("original")
    mf=tmp_path/"bundle.json";manifest(mf,[entry("runbook.md",classification="documentation",license_status="original")])
    bundle=tmp_path/"lab.tar.gz";build_bundle(str(root),str(mf),str(bundle))
    altered=tmp_path/"altered.tar.gz"
    with tarfile.open(bundle,"r:gz") as src,tarfile.open(altered,"w:gz") as dst:
        for member in src.getmembers():
            data=src.extractfile(member).read() if member.isfile() else b""
            if member.name=="runbook.md":data=b"tampered"
            import io
            info=tarfile.TarInfo(member.name);info.size=len(data);info.mode=member.mode
            dst.addfile(info,io.BytesIO(data))
    with pytest.raises(ValueError,match="checksum mismatch"):verify_bundle(str(altered))



def test_private_key_marker_is_detected_across_read_chunk_boundary(tmp_path):
    root = tmp_path / "source"
    root.mkdir()
    marker = b"-----BEGIN PRIVATE KEY-----"
    boundary = 1024 * 1024 - 8
    (root / "artifact.txt").write_bytes(b"x" * boundary + marker + b"\n")
    mf = tmp_path / "bundle.json"
    manifest(mf, [entry("artifact.txt")])
    with pytest.raises(PermissionError, match="private-key"):
        build_bundle(str(root), str(mf), str(tmp_path / "secret.tar.gz"))


def test_symlinked_parent_directory_is_rejected(tmp_path):
    root = tmp_path / "source"
    root.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "data.txt").write_text("outside")
    (root / "linked-dir").symlink_to(outside, target_is_directory=True)
    mf = tmp_path / "bundle.json"
    manifest(mf, [entry("linked-dir/data.txt")])
    with pytest.raises(ValueError, match="symlinked source paths"):
        build_bundle(str(root), str(mf), str(tmp_path / "symlink.tar.gz"))


def test_non_object_manifest_entry_is_rejected(tmp_path):
    root = tmp_path / "source"
    root.mkdir()
    mf = tmp_path / "bundle.json"
    manifest(mf, ["not-an-object"])
    with pytest.raises(ValueError, match="must be an object"):
        build_bundle(str(root), str(mf), str(tmp_path / "invalid.tar.gz"))
