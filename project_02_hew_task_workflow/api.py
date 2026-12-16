"""FastAPI adapter for the Project 02 workflow domain."""
from __future__ import annotations

import os
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from .engine import VersionConflict, WorkflowEngine, WorkflowError


class CreateTask(BaseModel):
    task_type: str = Field(min_length=1, max_length=80)
    facility_code: str = Field(min_length=2, max_length=32)
    assigned_to: str = Field(min_length=1, max_length=128)
    actor_id: str = Field(min_length=1, max_length=128)
    payload: dict[str, Any]


class TransitionTask(BaseModel):
    target: str
    actor_id: str = Field(min_length=1, max_length=128)
    actor_role: str
    expected_version: int = Field(ge=1)


def create_app(database_path: str | None = None) -> FastAPI:
    engine = WorkflowEngine(database_path or os.getenv("PROJECT02_DATABASE_PATH", "project02-workflow.sqlite3"))
    app = FastAPI(title="Project 02 — HEW Task & Encounter Workflow", version="0.1.0",
                  description="Synthetic-only task lifecycle and audit demonstration.")
    app.state.engine = engine

    @app.get("/health/live")
    def health():
        return {"status": "ok", "project": "02", "data_mode": "synthetic-only"}

    @app.post("/v1/tasks", status_code=201)
    def create_task(body: CreateTask):
        try:
            return engine.create_task(**body.model_dump())
        except WorkflowError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.get("/v1/tasks/{task_id}")
    def get_task(task_id: str):
        task = engine.get_task(task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="task not found")
        return task

    @app.post("/v1/tasks/{task_id}/transitions")
    def transition(task_id: str, body: TransitionTask,
                   idempotency_key: str = Header(alias="Idempotency-Key", min_length=8, max_length=128)):
        try:
            result = engine.transition(task_id=task_id, idempotency_key=idempotency_key, **body.model_dump())
        except VersionConflict as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        except WorkflowError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        if result is None:
            raise HTTPException(status_code=404, detail="task not found")
        return result

    @app.get("/v1/tasks/{task_id}/audit")
    def audit(task_id: str):
        if engine.get_task(task_id) is None:
            raise HTTPException(status_code=404, detail="task not found")
        return {"events": engine.audit_trail(task_id)}

    return app


app = create_app()
