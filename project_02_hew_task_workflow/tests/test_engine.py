import json

import pytest
from fastapi.testclient import TestClient

from project_02_hew_task_workflow.api import create_app
from project_02_hew_task_workflow.engine import VersionConflict, WorkflowEngine, WorkflowError


def make_task(engine):
    return engine.create_task(task_type="community_visit", facility_code="FIC-001",
                              assigned_to="hew-demo-01", actor_id="supervisor-demo",
                              payload={"fictional": True, "visit_reason": "routine_follow_up"})


def test_full_lifecycle_and_audit_metadata_only(tmp_path):
    engine = WorkflowEngine(str(tmp_path / "workflow.db"))
    task = make_task(engine)
    assert task["status"] == "assigned" and task["version"] == 1
    for target, role, version, key in [
        ("in_progress", "field_worker", 1, "event-key-001"),
        ("saved", "field_worker", 2, "event-key-002"),
        ("in_progress", "field_worker", 3, "event-key-003"),
        ("submitted", "field_worker", 4, "event-key-004"),
        ("needs_review", "supervisor", 5, "event-key-005"),
        ("accepted", "supervisor", 6, "event-key-006"),
    ]:
        task = engine.transition(task_id=task["task_id"], target=target, actor_id="actor-demo",
                                 actor_role=role, expected_version=version, idempotency_key=key)
    assert task["status"] == "accepted" and task["version"] == 7
    audit = engine.audit_trail(task["task_id"])
    assert len(audit) == 7
    assert all("payload" not in event and "visit_reason" not in json.dumps(event) for event in audit)


def test_rejects_role_escalation_and_invalid_transition(tmp_path):
    engine = WorkflowEngine(str(tmp_path / "workflow.db"))
    task = make_task(engine)
    with pytest.raises(WorkflowError):
        engine.transition(task_id=task["task_id"], target="accepted", actor_id="field-demo",
                          actor_role="field_worker", expected_version=1, idempotency_key="event-key-101")


def test_stale_version_conflict(tmp_path):
    engine = WorkflowEngine(str(tmp_path / "workflow.db"))
    task = make_task(engine)
    engine.transition(task_id=task["task_id"], target="in_progress", actor_id="field-demo",
                      actor_role="field_worker", expected_version=1, idempotency_key="event-key-201")
    with pytest.raises(VersionConflict):
        engine.transition(task_id=task["task_id"], target="saved", actor_id="field-demo",
                          actor_role="field_worker", expected_version=1, idempotency_key="event-key-202")


def test_idempotent_transition_replay(tmp_path):
    engine = WorkflowEngine(str(tmp_path / "workflow.db"))
    task = make_task(engine)
    first = engine.transition(task_id=task["task_id"], target="in_progress", actor_id="field-demo",
                              actor_role="field_worker", expected_version=1, idempotency_key="event-key-301")
    replay = engine.transition(task_id=task["task_id"], target="in_progress", actor_id="field-demo",
                               actor_role="field_worker", expected_version=1, idempotency_key="event-key-301")
    assert replay == first
    assert len(engine.audit_trail(task["task_id"])) == 2


def test_sqlite_persistence_after_engine_restart(tmp_path):
    db_path = str(tmp_path / "workflow.db")
    task = make_task(WorkflowEngine(db_path))
    restored = WorkflowEngine(db_path).get_task(task["task_id"])
    assert restored == task


def test_api_health_create_transition_and_audit(tmp_path):
    client = TestClient(create_app(str(tmp_path / "api.db")))
    assert client.get("/health/live").json()["data_mode"] == "synthetic-only"
    created = client.post("/v1/tasks", json={"task_type":"community_visit", "facility_code":"FIC-001",
        "assigned_to":"hew-demo-01", "actor_id":"supervisor-demo", "payload":{"fictional":True}})
    assert created.status_code == 201
    task = created.json()
    changed = client.post(f"/v1/tasks/{task['task_id']}/transitions", headers={"Idempotency-Key":"api-event-001"},
        json={"target":"in_progress", "actor_id":"hew-demo-01", "actor_role":"field_worker", "expected_version":1})
    assert changed.status_code == 200 and changed.json()["status"] == "in_progress"
    assert len(client.get(f"/v1/tasks/{task['task_id']}/audit").json()["events"]) == 2


def test_api_returns_conflict_for_stale_version(tmp_path):
    client = TestClient(create_app(str(tmp_path / "api.db")))
    created = client.post("/v1/tasks", json={"task_type":"community_visit", "facility_code":"FIC-001",
        "assigned_to":"hew-demo-01", "actor_id":"supervisor-demo", "payload":{}}).json()
    for key, target, version in [("api-event-101", "in_progress", 1), ("api-event-102", "saved", 1)]:
        response = client.post(f"/v1/tasks/{created['task_id']}/transitions", headers={"Idempotency-Key":key},
            json={"target":target, "actor_id":"hew-demo-01", "actor_role":"field_worker", "expected_version":version})
    assert response.status_code == 409


def test_idempotency_key_reuse_for_different_transition_is_rejected(tmp_path):
    engine = WorkflowEngine(str(tmp_path / "workflow.db"))
    task = make_task(engine)
    engine.transition(task_id=task["task_id"], target="in_progress", actor_id="field-demo",
                      actor_role="field_worker", expected_version=1, idempotency_key="event-key-401")
    with pytest.raises(WorkflowError, match="different transition request"):
        engine.transition(task_id=task["task_id"], target="saved", actor_id="field-demo",
                          actor_role="field_worker", expected_version=2, idempotency_key="event-key-401")


def test_accepted_task_is_terminal(tmp_path):
    engine = WorkflowEngine(str(tmp_path / "workflow.db"))
    task = make_task(engine)
    task = engine.transition(task_id=task["task_id"], target="in_progress", actor_id="field-demo",
                             actor_role="field_worker", expected_version=1, idempotency_key="event-key-501")
    task = engine.transition(task_id=task["task_id"], target="submitted", actor_id="field-demo",
                             actor_role="field_worker", expected_version=2, idempotency_key="event-key-502")
    task = engine.transition(task_id=task["task_id"], target="accepted", actor_id="supervisor-demo",
                             actor_role="supervisor", expected_version=3, idempotency_key="event-key-503")
    with pytest.raises(WorkflowError):
        engine.transition(task_id=task["task_id"], target="rejected", actor_id="supervisor-demo",
                          actor_role="supervisor", expected_version=4, idempotency_key="event-key-504")
