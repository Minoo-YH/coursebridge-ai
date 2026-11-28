import json

import pytest

from backend import create_app
from backend.providers.mock import MockProvider
from backend.repositories.memory import InMemoryAuditRepository


@pytest.fixture
def payload():
    return {
        "ects": 5,
        "hours": [36, 48, 40, 37],
        "sources": {
            "outcomes": "Students will understand OOP.",
            "materials": "Python variables and loops.",
            "exam": "Chapters will be announced later.",
        },
    }


@pytest.fixture
def repository():
    return InMemoryAuditRepository()


@pytest.fixture
def provider():
    return MockProvider(
        response=json.dumps(
            {
                "findings": [
                    {
                        "category": "assessment_ambiguity",
                        "summary": "Exam scope is unclear.",
                        "source": "exam",
                        "quote": "Chapters will be announced later.",
                        "action": "Publish the exam scope.",
                    }
                ]
            }
        )
    )


@pytest.fixture
def client(repository, provider):
    app = create_app(
        {
            "TESTING": True,
            "AUDIT_REPOSITORY": repository,
            "AI_PROVIDER_FACTORY": lambda: provider,
        }
    )

    return app.test_client()


def test_live_ai_audit_is_persisted(client, repository, payload):
    response = client.post("/api/audit", json=payload)
    data = response.get_json()

    assert response.status_code == 200
    assert data["mode"] == "live-ai"
    assert data["persistence_status"] == "saved"
    assert data["audit_id"]
    assert data["created_at"]

    record = repository.get_by_id(data["audit_id"])

    assert record is not None
    assert record.ects == 5
    assert record.workload.actual_hours == 161
    assert len(record.findings) == 1
    assert record.findings[0].source == "exam"


def test_database_failure_preserves_ai_result(client, repository, payload, monkeypatch):
    def fail(record):
        raise RuntimeError("Database unavailable")

    monkeypatch.setattr(repository, "save", fail)

    response = client.post("/api/audit", json=payload)
    data = response.get_json()

    assert response.status_code == 200
    assert data["mode"] == "live-ai"
    assert data["persistence_status"] == "failed"
    assert data["audit_id"] is None
    assert len(data["findings"]) == 1
    assert data["persistence_notice"]


def test_disabled_persistence(provider, payload):
    app = create_app(
        {
            "TESTING": True,
            "AI_PROVIDER_FACTORY": lambda: provider,
        }
    )

    response = app.test_client().post("/api/audit", json=payload)

    data = response.get_json()

    assert response.status_code == 200
    assert data["persistence_status"] == "disabled"
    assert data["audit_id"] is None


def test_calculation_only_is_persisted(repository, payload):
    app = create_app(
        {
            "TESTING": True,
            "AUDIT_REPOSITORY": repository,
            "AI_PROVIDER_FACTORY": lambda: None,
        }
    )

    response = app.test_client().post("/api/audit", json=payload)

    data = response.get_json()

    assert response.status_code == 200
    assert data["mode"] == "calculation-only"
    assert data["persistence_status"] == "saved"

    record = repository.get_by_id(data["audit_id"])

    assert record is not None
    assert record.findings == []
    assert record.mode == "calculation-only"


def test_invalid_request_is_not_persisted(client, repository):
    response = client.post("/api/audit", json={})

    assert response.status_code == 400
    assert repository.list_recent() == []


def test_ai_failure_is_not_persisted(client, repository, provider, payload):
    provider.response = "Invalid JSON"

    response = client.post("/api/audit", json=payload)

    assert response.status_code == 502
    assert repository.list_recent() == []
