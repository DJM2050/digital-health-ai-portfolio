from __future__ import annotations

import hashlib
import hmac
import json
import os
import uuid
from typing import Any

import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from project_41_platform.main import create_app as create_gateway_app
from project_42_sync_service.main import create_app as create_sync_app
from project_48_integrated_incident_pipeline.api import app as incident_app
from project_49_programme_performance.api import app as programme_app
from project_50_executive_intelligence.engine import build_executive_report
from project_51_end_to_end_workflow.ledger import WorkflowLedger


class SyncRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1, max_length=128)
    workflow_type: str = Field(min_length=1, max_length=80)
    facility_code: str = Field(min_length=2, max_length=32)
    captured_at_epoch_ms: int = Field(gt=0)
    payload: dict[str, Any]


class TelemetryEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    service: str = Field(min_length=1, max_length=80)
    status_code: int = Field(ge=100, le=599)
    latency_ms: float = Field(ge=0, le=3_600_000)
    timestamp: str = Field(min_length=1, max_length=64)
    correlation_id: str | None = Field(default=None, max_length=100)


class ProgrammeObservation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    month: str = Field(min_length=7, max_length=7)
    region: str = Field(min_length=1, max_length=80)
    facility_id: str = Field(min_length=1, max_length=80)
    indicator: str = Field(min_length=1, max_length=100)
    reported_value: str = Field(max_length=64)
    target_value: str = Field(max_length=64)
    completeness_pct: str = Field(max_length=16)
    reporting_delay_days: str = Field(max_length=16)


SENSITIVE_KEYS = {
    "patient_name", "first_name", "last_name", "date_of_birth", "phone",
    "email", "national_id", "medical_record_number",
}


def reject_sensitive_fields(value: Any) -> None:
    if isinstance(value, dict):
        forbidden = SENSITIVE_KEYS.intersection(str(key).lower() for key in value)
        if forbidden:
            raise ValueError("Sensitive or identifying fields are not accepted in this synthetic workflow")
        for child in value.values():
            reject_sensitive_fields(child)
    elif isinstance(value, list):
        for child in value:
            reject_sensitive_fields(child)


class WorkflowRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sync_record: SyncRecord
    fhir_resource: dict[str, Any]
    telemetry_events: list[TelemetryEvent] = Field(min_length=1, max_length=1000)
    programme_observations: list[ProgrammeObservation] = Field(min_length=1, max_length=25000)
    executive_evidence: dict[str, dict[str, Any] | None]


def create_app(
    sync_app: FastAPI | None = None,
    sync_token: str | None = None,
    workflow_token: str | None = None,
    gateway_audit_database_path: str | None = None,
    gateway_service_app: FastAPI | None = None,
    incident_service_app: FastAPI | None = None,
    programme_service_app: FastAPI | None = None,
    service_timeout_seconds: float = 5.0,
    workflow_database_path: str | None = None,
) -> FastAPI:
    """Compose injectable ASGI services so outages can be tested without live dependencies."""
    if service_timeout_seconds <= 0:
        raise ValueError("service_timeout_seconds must be greater than zero")
    resolved_sync_token = sync_token or os.getenv("PROJECT51_SYNC_API_TOKEN", "project51-synthetic-token")
    resolved_workflow_token = workflow_token or os.getenv("PROJECT51_WORKFLOW_API_TOKEN")
    database_path = os.getenv("PROJECT51_SYNC_DATABASE_PATH", "/tmp/project51-sync.sqlite3")
    sync_app = sync_app or create_sync_app(database_path=database_path, token=resolved_sync_token)
    gateway_audit_path = gateway_audit_database_path or os.getenv("PROJECT51_GATEWAY_AUDIT_DATABASE_PATH", "/tmp/project51-gateway-audit.sqlite3")
    gateway_app = gateway_service_app or create_gateway_app(
        token_roles_config={"project51-integration-token": "integration_engineer"},
        audit_database_path=gateway_audit_path,
    )
    resolved_incident_app = incident_service_app or incident_app
    resolved_programme_app = programme_service_app or programme_app
    app = FastAPI(title="Project 51 — End-to-End Digital Health Platform Workflow", version="1.3.0")
    app.state.gateway_app = gateway_app
    app.state.sync_app = sync_app
    app.state.service_timeout_seconds = service_timeout_seconds
    ledger_path = workflow_database_path or os.getenv('PROJECT51_WORKFLOW_DATABASE_PATH', '/tmp/project51-workflow-ledger.sqlite3')
    ledger = WorkflowLedger(ledger_path)
    app.state.workflow_ledger = ledger

    @app.middleware("http")
    async def correlation_context(request, call_next):
        correlation_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.correlation_id = correlation_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = correlation_id
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    @app.get("/health")
    def health():
        return {"status": "ok", "mode": "synthetic-integration", "live_health_systems": False}

    @app.get("/ready")
    def readiness():
        # ASGI dependencies are injected at construction; this is configuration readiness,
        # not a claim that external health systems or production infrastructure are available.
        configured = bool(resolved_workflow_token and resolved_sync_token)
        return {"ready": configured, "authentication_configured": configured,
                "dependency_mode": "in_process_asgi", "live_health_system_connections": False}

    @app.get("/v1/workflows/{run_id}")
    def get_workflow_run(
        run_id: str,
        authorization: str | None = Header(default=None, alias="Authorization"),
    ):
        if not resolved_workflow_token:
            raise HTTPException(status_code=503, detail="Workflow authentication is not configured.")
        expected = f"Bearer {resolved_workflow_token}"
        if not authorization or not hmac.compare_digest(authorization, expected):
            raise HTTPException(status_code=401, detail="Valid bearer token required.")
        record = ledger.get(run_id)
        if record is None:
            raise HTTPException(status_code=404, detail="Workflow run not found.")
        return record

    @app.get("/v1/workflows/{run_id}/integrity")
    def verify_workflow_integrity(
        run_id: str,
        authorization: str | None = Header(default=None, alias="Authorization"),
    ):
        if not resolved_workflow_token:
            raise HTTPException(status_code=503, detail="Workflow authentication is not configured.")
        expected = f"Bearer {resolved_workflow_token}"
        if not authorization or not hmac.compare_digest(authorization, expected):
            raise HTTPException(status_code=401, detail="Valid bearer token required.")
        if ledger.get(run_id) is None:
            raise HTTPException(status_code=404, detail="Workflow run not found.")
        return ledger.verify_integrity(run_id)

    @app.post("/v1/workflows/execute")
    async def execute(
        request: WorkflowRequest,
        http_request: Request,
        authorization: str | None = Header(default=None, alias="Authorization"),
    ):
        if not resolved_workflow_token:
            raise HTTPException(status_code=503, detail="Workflow authentication is not configured.")
        expected = f"Bearer {resolved_workflow_token}"
        if not authorization or not hmac.compare_digest(authorization, expected):
            raise HTTPException(status_code=401, detail="Valid bearer token required.")

        run_id = http_request.state.correlation_id
        request_fingerprint = hashlib.sha256(
            json.dumps(request.model_dump(), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        try:
            attempt = ledger.start(run_id, request_fingerprint)
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        trace: list[dict[str, Any]] = []
        current_step = "request_preflight"
        ledger.record(run_id, attempt, 0, "workflow_execution", "project_51", "started")

        def stage_failure(system: str, status_code: int, message: str, retryable: bool) -> HTTPException:
            trace.append({"step": current_step, "system": system, "status": "failed",
                          "http_status": status_code, "retryable": retryable})
            ledger.record(run_id, attempt, len(trace), current_step, system, "failed",
                          http_status=status_code, retryable=retryable)
            ledger.finish(run_id, "partial_failure" if len(trace) > 1 else "failed")
            response_status = 503 if retryable and status_code in (502, 503, 504) else status_code if 400 <= status_code < 500 else 502
            return HTTPException(status_code=response_status,
                detail={"workflow_status": "partial_failure" if trace[:-1] else "failed",
                        "run_id": run_id, "correlation_id": run_id, "failed_step": current_step,
                        "completed_steps": [item["step"] for item in trace if item["status"] == "completed"],
                        "trace": trace, "retryable": retryable,
                        "retry_instruction": "Retry the identical request with the same correlation ID or a new request ID; downstream idempotency keys remain stable." if retryable else "Do not retry automatically; correct the request or investigate the downstream response.",
                        "message": message[:500]})

        try:
            # Validate all deterministic inputs before the first durable write.
            reject_sensitive_fields(request.model_dump())

            current_step = "interoperability_validation"
            try:
                async with httpx.AsyncClient(transport=httpx.ASGITransport(app=gateway_app), base_url="http://project41.internal", timeout=service_timeout_seconds) as client:
                    validation_response = await client.post(
                        "/v1/fhir/validate",
                        headers={"Authorization": "Bearer project51-integration-token", "X-Request-ID": run_id},
                        json={"resource": request.fhir_resource},
                    )
            except (httpx.TimeoutException, httpx.RequestError) as exc:
                raise stage_failure("project_41", 504, f"Project 41 request failed: {type(exc).__name__}", True) from exc
            if validation_response.status_code >= 500:
                raise stage_failure("project_41", validation_response.status_code, "Project 41 interoperability service is unavailable.", True)
            if validation_response.status_code >= 400:
                raise stage_failure("project_41", validation_response.status_code, "Project 41 rejected the interoperability request.", False)
            validation = validation_response.json()
            if not validation.get("valid"):
                raise HTTPException(status_code=422, detail="FHIR resource failed Project 41 lightweight structural validation")
            trace.append({"step": current_step, "system": "project_41", "status": "completed",
                          "standard": validation.get("standard"), "validation_level": validation.get("validation_level")})
            ledger.record(run_id, attempt, len(trace), current_step, "project_41", "completed",
                          metadata={"standard": validation.get("standard"), "validation_level": validation.get("validation_level")})

            current_step = "offline_sync_ingestion"
            sync_body = {
                "id": request.sync_record.id,
                "schemaVersion": 1,
                "workflowType": request.sync_record.workflow_type,
                "facilityCode": request.sync_record.facility_code,
                "capturedAtEpochMs": request.sync_record.captured_at_epoch_ms,
                "payload": json.dumps(request.sync_record.payload, sort_keys=True, separators=(",", ":")),
            }
            try:
                async with httpx.AsyncClient(transport=httpx.ASGITransport(app=sync_app), base_url="http://project42.internal", timeout=service_timeout_seconds) as client:
                    sync_response = await client.post(
                        "/api/v1/encounters",
                        headers={"Authorization": f"Bearer {resolved_sync_token}", "Idempotency-Key": f"p51-{request_fingerprint}", "X-Request-ID": run_id},
                        json=sync_body,
                    )
            except (httpx.TimeoutException, httpx.RequestError) as exc:
                raise stage_failure("project_42", 504, f"Project 42 request failed: {type(exc).__name__}", True) from exc
            if sync_response.status_code == 409:
                raise HTTPException(status_code=409, detail={"system": "project_42", "conflict": sync_response.json().get("detail")})
            if sync_response.status_code >= 500:
                raise stage_failure("project_42", sync_response.status_code, "Project 42 sync service is unavailable.", True)
            if sync_response.status_code >= 400:
                raise stage_failure("project_42", sync_response.status_code, "Project 42 rejected the sync request.", False)
            sync_result = sync_response.json()
            trace.append({"step": current_step, "system": "project_42", "status": "completed",
                          "record_id": sync_result["id"], "version": sync_result["version"],
                          "replayed": sync_result.get("replayed", False)})
            ledger.record(run_id, attempt, len(trace), current_step, "project_42", "completed",
                          metadata={"record_id": sync_result["id"], "version": sync_result["version"],
                                    "replayed": sync_result.get("replayed", False)})

            current_step = "observability_to_incident_intelligence"
            try:
                async with httpx.AsyncClient(transport=httpx.ASGITransport(app=resolved_incident_app), base_url="http://project48.internal", timeout=service_timeout_seconds) as client:
                    incident_response = await client.post(
                        "/v1/pipeline",
                        headers={"Idempotency-Key": f"p51-inc-{request_fingerprint}", "X-Request-ID": run_id},
                        json={"events": [x.model_dump(exclude_none=True) for x in request.telemetry_events]},
                    )
            except (httpx.TimeoutException, httpx.RequestError) as exc:
                raise stage_failure("project_48", 504, f"Project 48 request failed: {type(exc).__name__}", True) from exc
            if incident_response.status_code >= 500:
                raise stage_failure("project_48", incident_response.status_code, "Project 48 incident workflow is unavailable.", True)
            if incident_response.status_code >= 400:
                raise stage_failure("project_48", incident_response.status_code, "Project 48 rejected the telemetry batch.", False)
            incident_result = incident_response.json()
            trace.append({"step": current_step, "system": "project_45_to_48", "status": "completed",
                          "incidents_considered": incident_result.get("project_46_incidents_considered", 0)})
            ledger.record(run_id, attempt, len(trace), current_step, "project_45_to_48", "completed",
                          metadata={"incidents_considered": incident_result.get("project_46_incidents_considered", 0)})

            current_step = "programme_performance_analytics"
            try:
                async with httpx.AsyncClient(transport=httpx.ASGITransport(app=resolved_programme_app), base_url="http://project49.internal", timeout=service_timeout_seconds) as client:
                    scorecard_response = await client.post(
                        "/v1/scorecard",
                        headers={"X-Request-ID": run_id},
                        json={"observations": [x.model_dump() for x in request.programme_observations]},
                    )
            except (httpx.TimeoutException, httpx.RequestError) as exc:
                raise stage_failure("project_49", 504, f"Project 49 request failed: {type(exc).__name__}", True) from exc
            if scorecard_response.status_code >= 500:
                raise stage_failure("project_49", scorecard_response.status_code, "Project 49 analytics service is unavailable.", True)
            if scorecard_response.status_code >= 400:
                raise stage_failure("project_49", scorecard_response.status_code, "Project 49 rejected the programme observations.", False)
            scorecard = scorecard_response.json()
            trace.append({"step": current_step, "system": "project_49", "status": "completed",
                          "accepted_observations": scorecard.get("accepted_observations")})
            ledger.record(run_id, attempt, len(trace), current_step, "project_49", "completed",
                          metadata={"accepted_observations": scorecard.get("accepted_observations")})

            current_step = "executive_evidence_consolidation"
            evidence = dict(request.executive_evidence)
            evidence["incident_pipeline"] = incident_result
            evidence["programme_scorecard"] = scorecard
            executive = build_executive_report(evidence)
            trace.append({"step": current_step, "system": "project_50", "status": "completed",
                          "overall_status": executive["overall_status"]})
            ledger.record(run_id, attempt, len(trace), current_step, "project_50", "completed",
                          metadata={"overall_status": executive["overall_status"]})
            ledger.finish(run_id, "completed_with_human_review_boundaries")
            return {
                "workflow_version": "1.2",
                "run_id": run_id,
                "correlation_id": run_id,
                "workflow_status": "completed_with_human_review_boundaries",
                "evidence_class": "synthetic_only",
                "trace": trace,
                "results": {
                    "sync": sync_result,
                    "interoperability": validation,
                    "incident_intelligence": incident_result,
                    "programme_scorecard": scorecard,
                    "executive_report": executive,
                },
                "decision_controls": {
                    "automated_release_authorized": False,
                    "automated_remediation_authorized": False,
                    "clinical_decision_authorized": False,
                    "funding_decision_authorized": False,
                    "human_review_required": True,
                    "live_health_system_connections": False,
                },
            }
        except HTTPException as exc:
            if attempt and (not trace or trace[-1].get("status") != "failed"):
                trace.append({"step": current_step, "system": "workflow_orchestration", "status": "failed",
                              "http_status": exc.status_code, "retryable": False})
                ledger.record(run_id, attempt, len(trace), current_step, "workflow_orchestration", "failed",
                              http_status=exc.status_code, retryable=False)
                ledger.finish(run_id, "partial_failure" if len(trace) > 1 else "failed")
            raise
        except ValueError as exc:
            if attempt:
                trace.append({"step": current_step, "system": "workflow_preflight", "status": "failed",
                              "http_status": 422, "retryable": False})
                ledger.record(run_id, attempt, len(trace), current_step, "workflow_preflight", "failed",
                              http_status=422, retryable=False)
                ledger.finish(run_id, "partial_failure" if len(trace) > 1 else "failed")
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except RuntimeError as exc:
            raise stage_failure("workflow_orchestration", 502, str(exc), False) from exc
        except Exception as exc:
            raise stage_failure("workflow_orchestration", 500, f"Unexpected orchestration error: {type(exc).__name__}", False) from exc

    return app


app = create_app()
