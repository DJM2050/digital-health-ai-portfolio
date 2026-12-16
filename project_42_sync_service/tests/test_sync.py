import json
import sqlite3

import pytest
from fastapi.testclient import TestClient

from project_42_sync_service.main import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(str(tmp_path / "sync.sqlite3"), token="test-sync-token")
    return TestClient(app)


def headers(key="idem-key-0001"):
    return {"Authorization": "Bearer test-sync-token", "Idempotency-Key": key}


def body(version=0, note="synthetic outreach visit"):
    return {"record_id": "fictional-record-001", "expected_version": version,
            "payload": {"workflow": "synthetic-community-visit", "note": note}}


def test_accepts_first_sync_and_increments_version(client):
    response = client.post("/v1/sync/encounters", headers=headers(), json=body())
    assert response.status_code == 200
    assert response.json()["version"] == 1
    assert response.json()["status"] == "accepted"


def test_same_idempotency_key_replays_without_duplicate_write(client):
    first = client.post("/v1/sync/encounters", headers=headers(), json=body())
    second = client.post("/v1/sync/encounters", headers=headers(), json=body())
    assert first.status_code == second.status_code == 200
    assert second.json()["replayed"] is True
    assert client.get("/v1/sync/encounters/fictional-record-001/version",
                      headers=headers("idem-key-version")).json()["version"] == 1


def test_reusing_key_for_different_request_is_rejected(client):
    client.post("/v1/sync/encounters", headers=headers(), json=body())
    response = client.post("/v1/sync/encounters", headers=headers(), json=body(note="changed"))
    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "IDEMPOTENCY_KEY_REUSED"


def test_stale_version_returns_explicit_conflict(client):
    client.post("/v1/sync/encounters", headers=headers(), json=body())
    response = client.post("/v1/sync/encounters",
                           headers=headers("idem-key-0002"), json=body(version=0, note="stale edit"))
    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "VERSION_CONFLICT"
    assert response.json()["detail"]["actual_version"] == 1


def test_valid_update_requires_current_version(client):
    client.post("/v1/sync/encounters", headers=headers(), json=body())
    response = client.post("/v1/sync/encounters",
                           headers=headers("idem-key-0002"), json=body(version=1, note="updated synthetic note"))
    assert response.status_code == 200
    assert response.json()["version"] == 2


def test_rejects_missing_or_invalid_authentication(client):
    assert client.post("/v1/sync/encounters", json=body()).status_code == 401
    assert client.post("/v1/sync/encounters",
                       headers={"Authorization": "Bearer wrong-token", "Idempotency-Key": "idem-key-0001"},
                       json=body()).status_code == 401


def test_audit_persists_metadata_without_payload_or_credentials(client, tmp_path):
    client.post("/v1/sync/encounters", headers=headers(), json=body(note="DO_NOT_STORE_THIS_TEXT"))
    db = sqlite3.connect(tmp_path / "sync.sqlite3")
    rows = db.execute("SELECT request_id, action, record_id, outcome FROM audit_events").fetchall()
    db.close()
    assert len(rows) == 1
    serialized = json.dumps(rows)
    assert "DO_NOT_STORE_THIS_TEXT" not in serialized
    assert "test-sync-token" not in serialized
    assert rows[0][1] == "encounter.sync"


def android_body(record_id="android-demo-record-001", payload='{"visitType":"routine_follow_up","clientReference":"SYNTHETIC-001"}'):
    return {
        "id": record_id,
        "schemaVersion": 1,
        "workflowType": "HOME_VISIT",
        "facilityCode": "DEMO_FACILITY_01",
        "capturedAtEpochMs": 1765000000000,
        "payload": payload,
    }


def test_android_client_contract_is_accepted(client):
    response = client.post("/api/v1/encounters", headers=headers("android-sync-0001"), json=android_body())
    assert response.status_code == 201
    assert response.json() == {
        "id": "android-demo-record-001",
        "version": 1,
        "status": "accepted",
        "replayed": False,
    }


def test_android_contract_exact_replay_is_idempotent(client):
    first = client.post("/api/v1/encounters", headers=headers("android-sync-0002"), json=android_body())
    replay = client.post("/api/v1/encounters", headers=headers("android-sync-0002"), json=android_body())
    assert first.status_code == replay.status_code == 201
    assert replay.json()["replayed"] is True
    version = client.get(
        "/v1/sync/encounters/android-demo-record-001/version",
        headers=headers("android-version-0001"),
    )
    assert version.json()["version"] == 1


def test_android_contract_rejects_non_json_payload(client):
    response = client.post(
        "/api/v1/encounters",
        headers=headers("android-sync-0003"),
        json=android_body(payload="not-json"),
    )
    assert response.status_code == 422


def test_android_contract_rejects_missing_authorization(client):
    response = client.post(
        "/api/v1/encounters",
        headers={"Idempotency-Key": "android-sync-0004"},
        json=android_body(),
    )
    assert response.status_code == 401
