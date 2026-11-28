from typing import Literal

from flask import Blueprint, current_app, jsonify, render_template, request
from pydantic import ValidationError

from backend.schemas.audit import AuditRequest
from backend.schemas.course import CourseMetadata
from backend.schemas.finding import AuditFinding
from backend.services.audit_service import AuditService
from backend.services.persistence_service import AuditPersistenceService
from backend.services.workload_service import WorkloadResult, WorkloadService

api_bp = Blueprint("api", __name__)


@api_bp.get("/")
def index():
    return render_template("index.html")


@api_bp.post("/api/audit")
def audit():
    try:
        payload = AuditRequest.model_validate(request.get_json(silent=True))
    except ValidationError:
        return jsonify(error="Invalid course data."), 400

    workload = WorkloadService().calculate(payload.ects, *payload.hours)

    result = {
        "budget": workload.expected_hours,
        "total": workload.actual_hours,
        "difference": workload.difference_hours,
    }

    try:
        provider_factory = current_app.config["AI_PROVIDER_FACTORY"]
        provider = provider_factory()

        if provider is None:
            return jsonify(
                **result,
                mode="calculation-only",
                **persist_audit(
                    payload.ects,
                    workload,
                    [],
                    "calculation-only",
                    course=payload.course,
                ),
                findings=[],
                notice="AI is not configured. Set GEMINI_API_KEY to enable document analysis.",
            )

        service = AuditService(provider)
        response = service.analyze_structured(payload.sources, course=payload.course)

        return jsonify(
            **result,
            mode="live-ai",
            **persist_audit(
                payload.ects,
                workload,
                response.findings,
                "live-ai",
                course=payload.course,
            ),
            findings=[finding.model_dump() for finding in response.findings],
            notice="AI suggestions require teacher review; exact quotes are checked, not semantic correctness.",
        )

    except Exception as exc:  # noqa: BLE001 - external service failure boundary
        current_app.logger.error("AI audit failed: %s", type(exc).__name__)

        return jsonify(
            **result,
            mode="calculation-only",
            findings=[],
            notice="AI analysis unavailable. Please retry later.",
        ), 502


def persist_audit(
    ects: float,
    workload: WorkloadResult,
    findings: list[AuditFinding],
    mode: Literal["live-ai", "calculation-only"],
    course: CourseMetadata | None = None,
) -> dict:
    """Persist audit results without interrupting analysis."""

    repository = current_app.config["AUDIT_REPOSITORY"]

    if repository is None:
        return {
            "persistence_status": "disabled",
            "audit_id": None,
            "created_at": None,
        }

    try:
        service = AuditPersistenceService(repository)

        record = service.save_audit(
            ects=ects,
            workload=workload,
            findings=findings,
            mode=mode,
            course=course,
        )

        return {
            "persistence_status": "saved",
            "audit_id": record.audit_id,
            "created_at": record.created_at.isoformat(),
        }

    except Exception as exc:  # noqa: BLE001 - external service failure boundary
        current_app.logger.error(
            "Audit persistence failed: %s",
            type(exc).__name__,
        )

        return {
            "persistence_status": "failed",
            "audit_id": None,
            "created_at": None,
            "persistence_notice": (
                "Analysis completed, but the audit could not be saved."
            ),
        }
