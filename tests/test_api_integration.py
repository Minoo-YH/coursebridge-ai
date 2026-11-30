import json
import logging
import re

import pytest
from google.genai.errors import ServerError

from backend import create_app
from backend.providers.mock import MockProvider


@pytest.fixture
def payload():
    return {
        "ects": 5,
        "hours": [36, 48, 40, 37],
        "sources": {
            "outcomes": "Learn Python programming.",
            "materials": "Python lectures and exercises.",
            "exam": "Exam chapters will be announced later.",
        },
    }


def make_finding(quote):
    return {
        "category": "Assessment ambiguity",
        "summary": "Exam scope is unclear.",
        "source": "exam",
        "quote": quote,
        "action": "Publish the exam scope.",
    }


def make_client(provider):
    app = create_app({
        "TESTING": True,
        "AI_PROVIDER_FACTORY": lambda: provider,
    })
    return app.test_client()


def test_successful_ai_audit(payload):
    raw = json.dumps({
        "findings": [
            make_finding(payload["sources"]["exam"])
        ]
    })

    client = make_client(MockProvider(raw))
    response = client.post("/api/audit", json=payload)

    assert response.status_code == 200
    assert response.json["mode"] == "live-ai"
    assert response.json["budget"] == 135
    assert response.json["total"] == 161
    assert response.json["difference"] == 26
    assert len(response.json["findings"]) == 1


def test_fabricated_evidence_filtered(payload):
    raw = json.dumps({
        "findings": [make_finding("Invented quote")]
    })

    client = make_client(MockProvider(raw))
    response = client.post("/api/audit", json=payload)

    assert response.status_code == 200
    assert response.json["findings"] == []


def test_calculation_only_mode(payload):
    client = make_client(None)
    response = client.post("/api/audit", json=payload)

    assert response.status_code == 200
    assert response.json["mode"] == "calculation-only"
    assert response.json["difference"] == 26
    assert response.json["findings"] == []


def test_invalid_ai_response(payload):
    client = make_client(MockProvider("Invalid JSON"))
    response = client.post("/api/audit", json=payload)

    assert response.status_code == 502
    assert response.json["mode"] == "calculation-only"
    assert response.json["difference"] == 26


def test_provider_failure(payload):
    def failing_factory():
        raise RuntimeError("Provider unavailable")

    app = create_app({
        "TESTING": True,
        "AI_PROVIDER_FACTORY": failing_factory,
    })

    response = app.test_client().post(
        "/api/audit", json=payload
    )

    assert response.status_code == 502
    assert response.json["findings"] == []
    assert response.json["difference"] == 26


def test_server_error_logs_safe_diagnostics_and_keeps_fallback(payload, caplog):
    error = ServerError(503, {"message": "private upstream response"})

    class ServerErrorProvider(MockProvider):
        def generate_structured(self, prompt, schema):
            raise error

    client = make_client(ServerErrorProvider())
    with caplog.at_level(logging.ERROR, logger="backend.api.routes"):
        response = client.post("/api/audit", json=payload)

    assert response.status_code == 502
    assert response.json["mode"] == "calculation-only"
    assert "exception_type=ServerError" in caplog.text
    assert "http_status=503" in caplog.text
    assert re.search(r"duration_ms=\d+", caplog.text)
    assert "private upstream response" not in caplog.text
    assert payload["sources"]["exam"] not in caplog.text


def test_invalid_request_does_not_call_ai():
    provider = MockProvider()
    client = make_client(provider)

    response = client.post("/api/audit", json={})

    assert response.status_code == 400
    assert provider.prompts == []
    