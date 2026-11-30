import time
from pathlib import Path
from typing import Literal

from flask import (
    Blueprint,
    current_app,
    jsonify,
    render_template,
    request,
    send_from_directory,
)
from pydantic import ValidationError

from backend.schemas.audit import AuditRequest
from backend.schemas.course import CourseMetadata
from backend.schemas.finding import AuditFinding
from backend.security import limiter
from backend.services.audit_service import AuditService
from backend.services.history_service import AuditHistoryService
from backend.services.persistence_service import AuditPersistenceService
from backend.services.workload_service import WorkloadResult, WorkloadService

api_bp = Blueprint("api", __name__)


@api_bp.get("/")
def index():
    dist = Path(current_app.root_path).parent / "frontend" / "dist"
    if (dist / "index.html").is_file():
        return send_from_directory(dist, "index.html")
    return render_template("index.html")


@api_bp.post("/api/audit")
@limiter.limit("5 per minute; 30 per day")
def audit():
    ai_started_at = time.perf_counter()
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
        current_app.logger.info(
            "AI audit completed: duration_ms=%d",
            int((time.perf_counter() - ai_started_at) * 1000),
        )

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
        status_code = getattr(exc, "code", None)
        if not isinstance(status_code, int) or not 100 <= status_code <= 599:
            status_code = "unknown"
        current_app.logger.error(
            "AI audit failed: exception_type=%s http_status=%s duration_ms=%d",
            type(exc).__name__,
            status_code,
            int((time.perf_counter() - ai_started_at) * 1000),
        )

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


@api_bp.get("/api/audits")
def list_audits():
    """Return recent curriculum audits."""

    if not current_app.config["HISTORY_ENABLED"]:
        return jsonify(error="Audit history is disabled."), 404

    repository = current_app.config["AUDIT_REPOSITORY"]

    if repository is None:
        return jsonify(error="Persistence is unavailable."), 503

    try:
        limit = int(request.args.get("limit", "20"))

        if not 1 <= limit <= 100:
            raise ValueError

    except ValueError:
        return jsonify(error="Limit must be between 1 and 100."), 400

    try:
        service = AuditHistoryService(repository)
        records = service.list_recent(limit)

        return jsonify(
            audits=[record.model_dump(mode="json") for record in records],
            count=len(records),
        )

    except Exception as exc:  # noqa: BLE001
        current_app.logger.error(
            "Audit history failed: %s",
            type(exc).__name__,
        )

        return jsonify(error="Audit history is unavailable."), 503


@api_bp.get("/api/audits/<audit_id>")
def get_audit(audit_id: str):
    """Return a specific curriculum audit."""

    if not current_app.config["HISTORY_ENABLED"]:
        return jsonify(error="Audit history is disabled."), 404

    repository = current_app.config["AUDIT_REPOSITORY"]

    if repository is None:
        return jsonify(error="Persistence is unavailable."), 503

    try:
        service = AuditHistoryService(repository)
        record = service.get_by_id(audit_id)

        if record is None:
            return jsonify(error="Audit not found."), 404

        return jsonify(record.model_dump(mode="json"))

    except Exception as exc:  # noqa: BLE001
        current_app.logger.error(
            "Audit retrieval failed: %s",
            type(exc).__name__,
        )

        return jsonify(error="Audit retrieval is unavailable."), 503
@api_bp.get("/assets/<path:filename>")
def frontend_assets(filename: str):
    dist = Path(current_app.root_path).parent / "frontend" / "dist"
    return send_from_directory(dist / "assets", filename)


@api_bp.get("/health")
def health():
    return jsonify(status="ok")