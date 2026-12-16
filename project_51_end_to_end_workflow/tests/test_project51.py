from fastapi.testclient import TestClient
from project_42_sync_service.main import create_app as create_sync_app
from project_51_end_to_end_workflow.pipeline import create_app
from project_51_end_to_end_workflow.ledger import WorkflowLedger


TOKEN = "project51-test-workflow-token"


def payload():
    return {
        "sync_record": {"id": "synthetic-encounter-001", "workflow_type": "community_followup", "facility_code": "SYN-FAC-01", "captured_at_epoch_ms": 1797331200000, "payload": {"visit_type": "routine", "completion": "complete"}},
        "fhir_resource": {"resourceType": "Observation", "status": "final", "code": {"text": "synthetic service indicator"}, "subject": {"reference": "Patient/synthetic-001"}},
        "telemetry_events": [{"service": "sync-api", "status_code": 503, "latency_ms": 2400, "timestamp": "2026-12-15T10:00:00Z", "correlation_id": "synthetic-corr-001"}],
        "programme_observations": [{"month": "2026-12", "region": "Synthetic North", "facility_id": "SYN-FAC-01", "indicator": "followup_completion", "reported_value": "80", "target_value": "90", "completeness_pct": "98", "reporting_delay_days": "1"}],
        "executive_evidence": {
            "ai_evaluation": {"case_count": 12, "metrics": {"citation_precision": 0.9, "abstention_accuracy": 0.9}},
            "data_quality": {"input_rows": 10, "accepted_rows": 10, "rejected_rows": 0},
            "forecast": {"series_evaluated": 4},
            "ai_governance": {"decision": "HOLD_FOR_HUMAN_REVIEW", "summary": {"passed": 2, "failed": 1}},
            "operational_ml": {"governance": {"decision": "HOLD_FOR_HUMAN_REVIEW"}},
            "operations": {"incident_metrics": {"active_incidents": 1}},
            "incident_pipeline": None,
            "programme_scorecard": None,
        },
    }


def client_for(tmp_path, workflow_token=TOKEN):
    sync = create_sync_app(database_path=str(tmp_path / "sync.sqlite3"), token="project51-synthetic-token")
    return TestClient(create_app(sync_app=sync, workflow_token=workflow_token,
        gateway_audit_database_path=str(tmp_path / "gateway-audit.sqlite3"),
        workflow_database_path=str(tmp_path / "workflow-ledger.sqlite3")))


def post(client, data=None, token=TOKEN):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return client.post("/v1/workflows/execute", json=data or payload(), headers=headers)


def test_complete_workflow_crosses_real_service_http_boundaries(tmp_path):
    client = client_for(tmp_path)
    response = post(client)
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["workflow_status"] == "completed_with_human_review_boundaries"
    assert response.headers["x-request-id"] == result["correlation_id"]
    assert result["correlation_id"] == result["run_id"]
    gateway_audit = client.app.state.gateway_app
    audit_client = TestClient(gateway_audit)
    audit_response = audit_client.get("/v1/audit/events", headers={"Authorization": "Bearer project51-integration-token"})
    assert audit_response.status_code == 403
    assert gateway_audit.state.audit_database_path == str(tmp_path / "gateway-audit.sqlite3")
    assert [x["system"] for x in result["trace"]] == ["project_41", "project_42", "project_45_to_48", "project_49", "project_50"]
    assert result["results"]["sync"]["status"] == "accepted"
    assert result["results"]["interoperability"]["valid"] is True
    assert result["results"]["programme_scorecard"]["accepted_observations"] == 1
    assert result["results"]["executive_report"]["evidence_class"] == "synthetic_portfolio_integration"
    assert result["decision_controls"]["automated_remediation_authorized"] is False
    assert result["decision_controls"]["clinical_decision_authorized"] is False
    replay = post(client)
    assert replay.status_code == 200, replay.text
    assert replay.json()["results"]["sync"]["replayed"] is True


def test_workflow_requires_bearer_authentication(tmp_path):
    client = client_for(tmp_path)
    assert post(client, token=None).status_code == 401
    assert post(client, token="wrong-token").status_code == 401


def test_workflow_fails_closed_when_authentication_is_not_configured(tmp_path):
    client = client_for(tmp_path, workflow_token="")
    response = post(client, token=None)
    assert response.status_code == 503
    assert "not configured" in response.json()["detail"]


def test_invalid_fhir_stops_pipeline_before_incident_processing(tmp_path):
    data = payload()
    data["fhir_resource"] = {"resourceType": "UnknownResource", "status": "invalid"}
    response = post(client_for(tmp_path), data)
    assert response.status_code == 422
    assert "FHIR" in response.json()["detail"]


def test_undeclared_patient_fields_are_rejected_at_workflow_boundary(tmp_path):
    data = payload()
    data["sync_record"]["payload"]["nested"] = {"patient_name": "Not permitted"}
    response = post(client_for(tmp_path), data)
    assert response.status_code == 422
    assert "Sensitive or identifying fields" in response.json()["detail"]


def test_changed_payload_for_same_offline_record_surfaces_version_conflict(tmp_path):
    client = client_for(tmp_path)
    assert post(client, payload()).status_code == 200
    changed = payload()
    changed["sync_record"]["payload"]["completion"] = "amended"
    conflict = post(client, changed)
    assert conflict.status_code == 409
    assert conflict.json()["detail"]["system"] == "project_42"


def test_oversized_telemetry_batch_is_rejected_by_contract(tmp_path):
    data = payload()
    data["telemetry_events"] = data["telemetry_events"] * 1001
    assert post(client_for(tmp_path), data).status_code == 422


def test_unexpected_top_level_fields_are_rejected(tmp_path):
    data = payload()
    data["debug_override"] = True
    assert post(client_for(tmp_path), data).status_code == 422



def test_pipeline_identity_is_independent_of_platform_environment_tokens(tmp_path, monkeypatch):
    monkeypatch.setenv("PLATFORM_TOKENS", '{"attacker-controlled-token":"platform_admin"}')
    client = client_for(tmp_path)
    response = post(client)
    assert response.status_code == 200, response.text
    assert __import__("os").environ["PLATFORM_TOKENS"] == '{"attacker-controlled-token":"platform_admin"}'


def test_invalid_fhir_is_rejected_before_any_durable_sync_write(tmp_path):
    sync = create_sync_app(database_path=str(tmp_path / "preflight-sync.sqlite3"), token="project51-synthetic-token")
    client = TestClient(create_app(sync_app=sync, workflow_token=TOKEN,
                                   gateway_audit_database_path=str(tmp_path / "preflight-audit.sqlite3")))
    data = payload()
    data["fhir_resource"] = {"resourceType": "UnknownResource", "status": "invalid"}
    response = post(client, data)
    assert response.status_code == 422
    version = TestClient(sync).get(
        "/v1/sync/encounters/synthetic-encounter-001/version",
        headers={"Authorization": "Bearer project51-synthetic-token"},
    )
    assert version.status_code == 404


def test_gateway_unavailable_fails_before_sync_and_preserves_correlation(tmp_path):
    from fastapi import FastAPI
    from fastapi.responses import JSONResponse

    unavailable = FastAPI()

    @unavailable.post("/v1/fhir/validate")
    def unavailable_validation():
        return JSONResponse(status_code=503, content={"detail": "synthetic outage"})

    sync = create_sync_app(database_path=str(tmp_path / "gateway-outage.sqlite3"), token="project51-synthetic-token")
    app = create_app(sync_app=sync, workflow_token=TOKEN, gateway_service_app=unavailable,
                     gateway_audit_database_path=str(tmp_path / "gateway-outage-audit.sqlite3"))
    client = TestClient(app)
    response = client.post("/v1/workflows/execute", json=payload(),
                           headers={"Authorization": f"Bearer {TOKEN}", "X-Request-ID": "fault-injection-gateway-001"})
    assert response.status_code == 503
    detail = response.json()["detail"]
    assert detail["workflow_status"] == "failed"
    assert detail["failed_step"] == "interoperability_validation"
    assert detail["retryable"] is True
    assert detail["completed_steps"] == []
    assert response.headers["x-request-id"] == "fault-injection-gateway-001"
    version = TestClient(sync).get(
        "/v1/sync/encounters/synthetic-encounter-001/version",
        headers={"Authorization": "Bearer project51-synthetic-token"},
    )
    assert version.status_code == 404


def test_project48_outage_returns_partial_failure_and_same_request_recovers_idempotently(tmp_path):
    from fastapi import FastAPI
    from fastapi.responses import JSONResponse
    from project_48_integrated_incident_pipeline.api import app as recovered_incident_app

    unavailable = FastAPI()

    @unavailable.post("/v1/pipeline")
    def incident_outage():
        return JSONResponse(status_code=503, content={"detail": "synthetic outage"})

    sync = create_sync_app(database_path=str(tmp_path / "recovery-sync.sqlite3"), token="project51-synthetic-token")
    audit_path = str(tmp_path / "recovery-audit.sqlite3")
    failed_client = TestClient(create_app(sync_app=sync, workflow_token=TOKEN,
        gateway_audit_database_path=audit_path, incident_service_app=unavailable))
    headers = {"Authorization": f"Bearer {TOKEN}", "X-Request-ID": "fault-injection-incident-001"}
    failed = failed_client.post("/v1/workflows/execute", json=payload(), headers=headers)
    assert failed.status_code == 503
    detail = failed.json()["detail"]
    assert detail["workflow_status"] == "partial_failure"
    assert detail["failed_step"] == "observability_to_incident_intelligence"
    assert detail["completed_steps"] == ["interoperability_validation", "offline_sync_ingestion"]
    assert detail["trace"][-1]["status"] == "failed"
    assert detail["retryable"] is True
    assert failed.headers["x-request-id"] == "fault-injection-incident-001"

    recovered_client = TestClient(create_app(sync_app=sync, workflow_token=TOKEN,
        gateway_audit_database_path=audit_path, incident_service_app=recovered_incident_app))
    recovered = recovered_client.post("/v1/workflows/execute", json=payload(),
        headers={"Authorization": f"Bearer {TOKEN}", "X-Request-ID": "fault-injection-incident-002"})
    assert recovered.status_code == 200, recovered.text
    assert recovered.json()["results"]["sync"]["replayed"] is True
    assert recovered.json()["workflow_status"] == "completed_with_human_review_boundaries"


def test_readiness_reports_missing_workflow_authentication(tmp_path):
    client = TestClient(create_app(workflow_token="",
        gateway_audit_database_path=str(tmp_path / "readiness-audit.sqlite3")))
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["ready"] is False
    assert response.json()["live_health_system_connections"] is False


def test_workflow_ledger_survives_app_restart_and_records_retry_attempts(tmp_path):
    sync_path = str(tmp_path / "durable-sync.sqlite3")
    ledger_path = str(tmp_path / "durable-ledger.sqlite3")
    audit_path = str(tmp_path / "durable-audit.sqlite3")
    sync = create_sync_app(database_path=sync_path, token="project51-synthetic-token")
    first_app = create_app(sync_app=sync, workflow_token=TOKEN,
                           gateway_audit_database_path=audit_path,
                           workflow_database_path=ledger_path)
    first_client = TestClient(first_app)
    headers = {"Authorization": f"Bearer {TOKEN}", "X-Request-ID": "durable-run-001"}
    completed = first_client.post("/v1/workflows/execute", json=payload(), headers=headers)
    assert completed.status_code == 200, completed.text

    # A newly constructed app instance reads the same durable journal after restart.
    restarted_sync = create_sync_app(database_path=sync_path, token="project51-synthetic-token")
    restarted_app = create_app(sync_app=restarted_sync, workflow_token=TOKEN,
                               gateway_audit_database_path=audit_path,
                               workflow_database_path=ledger_path)
    restarted_client = TestClient(restarted_app)
    lookup = restarted_client.get("/v1/workflows/durable-run-001",
        headers={"Authorization": f"Bearer {TOKEN}"})
    assert lookup.status_code == 200
    assert lookup.json()["status"] == "completed_with_human_review_boundaries"
    assert lookup.json()["attempt"] == 1
    assert [event["status"] for event in lookup.json()["trace"] if event["sequence"] > 0] == ["completed"] * 5

    # Replaying the same request under the same run ID creates a new attempt,
    # while Project 42 safely replays its durable idempotency receipt.
    replay = restarted_client.post("/v1/workflows/execute", json=payload(), headers=headers)
    assert replay.status_code == 200, replay.text
    assert replay.json()["results"]["sync"]["replayed"] is True
    latest = restarted_client.get("/v1/workflows/durable-run-001",
        headers={"Authorization": f"Bearer {TOKEN}"}).json()
    assert latest["attempt"] == 2
    assert latest["status"] == "completed_with_human_review_boundaries"


def test_workflow_run_id_cannot_be_reused_for_a_different_request(tmp_path):
    client = client_for(tmp_path)
    headers = {"Authorization": f"Bearer {TOKEN}", "X-Request-ID": "durable-run-conflict"}
    first = client.post("/v1/workflows/execute", json=payload(), headers=headers)
    assert first.status_code == 200
    changed = payload()
    changed["programme_observations"][0]["reported_value"] = "81"
    conflict = client.post("/v1/workflows/execute", json=changed, headers=headers)
    assert conflict.status_code == 409
    assert "different request fingerprint" in conflict.json()["detail"]


def test_workflow_ledger_lookup_requires_authentication_and_hides_unknown_runs(tmp_path):
    client = client_for(tmp_path)
    assert client.get("/v1/workflows/not-a-run").status_code == 401
    assert client.get("/v1/workflows/not-a-run",
        headers={"Authorization": f"Bearer {TOKEN}"}).status_code == 404


def test_workflow_ledger_never_persists_sensitive_request_values(tmp_path):
    import sqlite3

    client = client_for(tmp_path)
    data = payload()
    data["executive_evidence"]["operations"]["patient_name"] = "Synthetic Forbidden Value"
    response = post(client, data)
    assert response.status_code == 422
    db_path = tmp_path / "workflow-ledger.sqlite3"
    with sqlite3.connect(db_path) as db:
        stored = " ".join(str(row) for row in db.execute(
            "SELECT safe_metadata FROM workflow_events").fetchall())
    assert "Synthetic Forbidden Value" not in stored
    assert "patient_name" not in stored


def test_workflow_event_chain_is_valid_and_append_only(tmp_path):
    import sqlite3

    client = client_for(tmp_path)
    response = client.post("/v1/workflows/execute", json=payload(),
        headers={"Authorization": f"Bearer {TOKEN}", "X-Request-ID": "hash-chain-run-001"})
    assert response.status_code == 200, response.text
    headers = {"Authorization": f"Bearer {TOKEN}"}
    integrity = client.get("/v1/workflows/hash-chain-run-001/integrity", headers=headers)
    assert integrity.status_code == 200
    assert integrity.json()["valid"] is True
    assert integrity.json()["event_count"] == 6

    database_path = tmp_path / "workflow-ledger.sqlite3"
    with sqlite3.connect(database_path) as db:
        try:
            db.execute("UPDATE workflow_events SET status='tampered' WHERE run_id=? AND sequence=1",
                       ("hash-chain-run-001",))
        except sqlite3.IntegrityError as exc:
            assert "append-only" in str(exc)
        else:
            raise AssertionError("workflow event update unexpectedly succeeded")


def test_workflow_hash_chain_detects_out_of_band_database_tampering(tmp_path):
    import sqlite3

    client = client_for(tmp_path)
    response = client.post("/v1/workflows/execute", json=payload(),
        headers={"Authorization": f"Bearer {TOKEN}", "X-Request-ID": "hash-chain-tamper-001"})
    assert response.status_code == 200, response.text

    database_path = tmp_path / "workflow-ledger.sqlite3"
    with sqlite3.connect(database_path) as db:
        # Simulate an administrator bypassing the append-only trigger.
        db.execute("DROP TRIGGER workflow_events_no_update")
        db.execute("UPDATE workflow_events SET status='tampered' WHERE run_id=? AND sequence=1",
                   ("hash-chain-tamper-001",))

    integrity = client.get("/v1/workflows/hash-chain-tamper-001/integrity",
        headers={"Authorization": f"Bearer {TOKEN}"})
    assert integrity.status_code == 200
    assert integrity.json()["valid"] is False
    assert integrity.json()["first_invalid_event_id"] == 2


def test_workflow_hash_chain_remains_valid_across_retries(tmp_path):
    client = client_for(tmp_path)
    headers = {"Authorization": f"Bearer {TOKEN}", "X-Request-ID": "hash-chain-retry-001"}
    first = client.post("/v1/workflows/execute", json=payload(), headers=headers)
    assert first.status_code == 200
    second = client.post("/v1/workflows/execute", json=payload(), headers=headers)
    assert second.status_code == 200
    integrity = client.get("/v1/workflows/hash-chain-retry-001/integrity",
        headers={"Authorization": f"Bearer {TOKEN}"})
    assert integrity.status_code == 200
    assert integrity.json()["valid"] is True
    assert integrity.json()["event_count"] == 12


def test_ledger_backup_restores_runs_and_verifies_every_hash_chain(tmp_path):
    client = client_for(tmp_path)
    response = client.post("/v1/workflows/execute", json=payload(),
        headers={"Authorization": f"Bearer {TOKEN}", "X-Request-ID": "backup-run-001"})
    assert response.status_code == 200, response.text

    backup_path = tmp_path / "backup" / "workflow-ledger-backup.sqlite3"
    result = client.app.state.workflow_ledger.backup_to(str(backup_path))
    assert result["valid"] is True
    assert result["run_count"] == 1
    assert result["event_count"] == 6

    restored = WorkflowLedger(str(backup_path))
    record = restored.get("backup-run-001")
    assert record is not None
    assert record["status"] == "completed_with_human_review_boundaries"
    assert record["integrity"]["valid"] is True
    assert len(record["trace"]) == 6


def test_legacy_workflow_ledger_schema_migrates_to_valid_hash_chain(tmp_path):
    import sqlite3

    database_path = tmp_path / "legacy-ledger.sqlite3"
    with sqlite3.connect(database_path) as db:
        db.execute("""CREATE TABLE workflow_runs (
            run_id TEXT PRIMARY KEY, request_fingerprint TEXT NOT NULL, status TEXT NOT NULL,
            attempt INTEGER NOT NULL DEFAULT 0, started_at TEXT NOT NULL,
            updated_at TEXT NOT NULL, completed_at TEXT)""")
        db.execute("""CREATE TABLE workflow_events (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL REFERENCES workflow_runs(run_id),
            attempt INTEGER NOT NULL, sequence INTEGER NOT NULL, step TEXT NOT NULL,
            system TEXT NOT NULL, status TEXT NOT NULL, http_status INTEGER,
            retryable INTEGER, safe_metadata TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL, UNIQUE(run_id, attempt, sequence))""")
        db.execute("INSERT INTO workflow_runs VALUES(?,?,?,?,?,?,?)",
            ("legacy-run-001", "fingerprint", "completed", 1, "2026-12-16T00:00:00+00:00",
             "2026-12-16T00:00:01+00:00", "2026-12-16T00:00:01+00:00"))
        db.execute("""INSERT INTO workflow_events
            (run_id, attempt, sequence, step, system, status, safe_metadata, created_at)
            VALUES(?,?,?,?,?,?,?,?)""",
            ("legacy-run-001", 1, 0, "workflow_execution", "project_51", "started", "{}",
             "2026-12-16T00:00:00+00:00"))

    migrated = WorkflowLedger(str(database_path))
    integrity = migrated.verify_integrity("legacy-run-001")
    assert integrity["valid"] is True
    assert integrity["event_count"] == 1
    with sqlite3.connect(database_path) as db:
        columns = {row[1] for row in db.execute("PRAGMA table_info(workflow_events)")}
    assert {"previous_hash", "event_hash"}.issubset(columns)
