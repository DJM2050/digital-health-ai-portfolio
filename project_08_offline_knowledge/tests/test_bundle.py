import json
from pathlib import Path
import pytest
from project_08_offline_knowledge.engine import BundleError,issue_bundle,verify_bundle,install_bundle
KEY=b"unit-test-signing-key-which-is-at-least-32-bytes-long"
NOW="2026-12-16T12:00:00Z"
def entries(): return json.loads((Path(__file__).parents[1]/"fixtures/content.json").read_text(encoding="utf-8"))
def bundle(version="1.0.0",expires="2027-01-15T12:00:00Z"):
 return issue_bundle(bundle_id="demo-job-aids",version=version,issued_at=NOW,expires_at=expires,content=entries(),key_id="test-key-1",signing_key=KEY)
def test_signature_and_content_verified():
 b=bundle(); r=verify_bundle(b,keyring={"test-key-1":KEY},now=NOW); assert r["valid"] and r["content_count"]==3
def test_tampering_rejected():
 b=bundle(); b["payload"]["content"][0]["body"]+=" altered"
 with pytest.raises(BundleError): verify_bundle(b,keyring={"test-key-1":KEY},now=NOW)
def test_unknown_key_and_wrong_key_rejected():
 b=bundle()
 with pytest.raises(BundleError): verify_bundle(b,keyring={},now=NOW)
 with pytest.raises(BundleError): verify_bundle(b,keyring={"test-key-1":b"x"*40},now=NOW)
def test_expired_and_not_yet_valid_rejected():
 with pytest.raises(BundleError): verify_bundle(bundle(expires="2026-12-16T11:59:59Z"),keyring={"test-key-1":KEY},now=NOW)
 b=issue_bundle(bundle_id="demo-job-aids",version="1.0.0",issued_at="2026-12-17T00:00:00Z",expires_at="2027-01-15T00:00:00Z",content=entries(),key_id="test-key-1",signing_key=KEY)
 with pytest.raises(BundleError): verify_bundle(b,keyring={"test-key-1":KEY},now=NOW)
def test_version_rollback_rejected():
 with pytest.raises(BundleError): verify_bundle(bundle("1.2.0"),keyring={"test-key-1":KEY},now=NOW,installed_version="1.2.0")
 with pytest.raises(BundleError): verify_bundle(bundle("1.1.0"),keyring={"test-key-1":KEY},now=NOW,installed_version="1.2.0")
def test_key_rotation_uses_key_id():
 b=issue_bundle(bundle_id="demo-job-aids",version="2.0.0",issued_at=NOW,expires_at="2027-01-15T12:00:00Z",content=entries(),key_id="rotated-key-2",signing_key=b"rotated-signing-key-which-is-long-enough-123456")
 assert verify_bundle(b,keyring={"rotated-key-2":b"rotated-signing-key-which-is-long-enough-123456"},now=NOW)["key_id"]=="rotated-key-2"
def test_install_is_atomic_and_blocks_downgrade(tmp_path):
 dest=tmp_path/"cache"/"bundle.json"; state=tmp_path/"state"/"installed.json"; b=bundle()
 r=install_bundle(b,keyring={"test-key-1":KEY},now=NOW,destination=dest,state_path=state); assert r["installed"] and dest.exists()
 with pytest.raises(BundleError): install_bundle(b,keyring={"test-key-1":KEY},now=NOW,destination=dest,state_path=state)
def test_duplicate_content_rejected():
 e=entries(); e.append(e[0])
 with pytest.raises(BundleError): issue_bundle(bundle_id="demo-job-aids",version="1.0.0",issued_at=NOW,expires_at="2027-01-15T12:00:00Z",content=e,key_id="test-key-1",signing_key=KEY)
