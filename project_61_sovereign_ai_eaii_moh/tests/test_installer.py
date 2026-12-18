import json
import pytest
from project_61_sovereign_ai_eaii_moh.bundle import build_bundle
from project_61_sovereign_ai_eaii_moh.installer import install_bundle

def test_install_verified_bundle_into_empty_directory(tmp_path):
    source=tmp_path/"source";source.mkdir()
    (source/"README.md").write_text("Synthetic installation instructions")
    (source/"scripts").mkdir();(source/"scripts"/"check.sh").write_text("#!/bin/sh\necho synthetic\n")
    manifest=tmp_path/"manifest.json"
    manifest.write_text(json.dumps({"schema":"sovereign-ai-bundle.v1","bundle_id":"install-test",
      "files":[
        {"source":"README.md","destination":"README.md","data_classification":"documentation",
         "licence_status":"original","purpose":"synthetic instructions"},
        {"source":"scripts/check.sh","destination":"scripts/check.sh","data_classification":"source_code",
         "licence_status":"original","purpose":"synthetic verifier"}]}))
    bundle=tmp_path/"offline.tar.gz";build_bundle(str(source),str(manifest),str(bundle))
    target=tmp_path/"installed"
    result=install_bundle(str(bundle),str(target))
    assert result["installed"] is True and result["installed_files"]==2
    assert (target/"README.md").read_text()=="Synthetic installation instructions"
    assert (target/"scripts"/"check.sh").exists()

def test_install_refuses_to_overwrite_existing_contents(tmp_path):
    source=tmp_path/"source";source.mkdir();(source/"a.txt").write_text("x")
    manifest=tmp_path/"manifest.json"
    manifest.write_text(json.dumps({"schema":"sovereign-ai-bundle.v1","bundle_id":"install-test",
      "files":[{"source":"a.txt","destination":"a.txt","data_classification":"documentation",
        "licence_status":"original","purpose":"fixture"}]}))
    bundle=tmp_path/"offline.tar.gz";build_bundle(str(source),str(manifest),str(bundle))
    target=tmp_path/"existing";target.mkdir();(target/"keep.txt").write_text("keep")
    with pytest.raises(FileExistsError):install_bundle(str(bundle),str(target))
