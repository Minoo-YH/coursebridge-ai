from flask import Blueprint, current_app, jsonify, render_template, request
from pydantic import ValidationError

from backend.schemas.audit import AuditRequest
from backend.services.audit_service import AuditService
from backend.services.workload_service import WorkloadService


api_bp = Blueprint("api", __name__)


@api_bp.get("/")
def index():
    return render_template("index.html")


@api_bp.post("/api/audit")
def audit():
    try:
        payload = AuditRequest.model_validate(
            request.get_json(silent=True)
        )
    except ValidationError:
        return jsonify(error="Invalid course data."), 400

    workload = WorkloadService().calculate(
        payload.ects, *payload.hours
    )

    result = dict(
        budget=workload.expected_hours,
        total=workload.actual_hours,
        difference=workload.difference_hours,
    )

    try:
        provider_factory = current_app.config["AI_PROVIDER_FACTORY"]
        provider = provider_factory()

        if provider is None:
            return jsonify(
                **result,
                mode="calculation-only",
                findings=[],
                notice="AI is not configured. Set GEMINI_API_KEY to enable document analysis.",
            )

        service = AuditService(provider)
        response = service.analyze_structured(payload.sources)

        return jsonify(
            **result,
            mode="live-ai",
            findings=[
                finding.model_dump()
                for finding in response.findings
            ],
            notice="AI suggestions require teacher review; exact quotes are checked, not semantic correctness.",
        )

    except Exception as exc:
        current_app.logger.error(
            "AI audit failed: %s", type(exc).__name__
        )

        return jsonify(
            **result,
            mode="calculation-only",
            findings=[],
            notice="AI analysis unavailable. Please retry later.",
        ), 502
