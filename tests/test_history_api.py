from unittest.mock import Mock

import pytest

from backend import create_app
from backend.repositories.memory import InMemoryAuditRepository
from backend.schemas.course import CourseMetadata
from backend.schemas.persistence import AuditRecord, WorkloadSnapshot


@pytest.fixture
def repository():
    return InMemoryAuditRepository()


@pytest.fixture
def client(repository):
    app = create_app(
        {
            "TESTING": True,
            "HISTORY_ENABLED": True,
            "AUDIT_REPOSITORY": repository,
        }
    )

    return app.test_client()


def make_record(name="Python Programming"):
    return AuditRecord(
        course=CourseMetadata(
            course_name=name,
            grading_scale="0-5",
        ),
        ects=5,
        workload=WorkloadSnapshot(
            expected_hours=135,
            actual_hours=161,
            difference_hours=26,
            deviation_percentage=19.26,
            status="overloaded",
        ),
        mode="calculation-only",
    )


def test_empty_history(client):
    response = client.get("/api/audits")

    assert response.status_code == 200
    assert response.get_json() == {
        "audits": [],
        "count": 0,
    }


def test_list_audits(client, repository):
    repository.save(make_record())

    response = client.get("/api/audits")
    data = response.get_json()

    assert response.status_code == 200
    assert data["count"] == 1
    assert data["audits"][0]["course"]["course_name"] == ("Python Programming")


def test_get_audit_details(client, repository):
    record = repository.save(make_record())

    response = client.get(f"/api/audits/{record.audit_id}")

    assert response.status_code == 200
    assert response.get_json() == record.model_dump(mode="json")


def test_audit_not_found(client):
    response = client.get("/api/audits/unknown")

    assert response.status_code == 404


def test_history_limit(client, repository):
    repository.save(make_record("Python"))
    repository.save(make_record("Databases"))
    repository.save(make_record("Web Development"))

    response = client.get("/api/audits?limit=2")

    assert response.status_code == 200
    assert response.get_json()["count"] == 2


@pytest.mark.parametrize(
    "limit",
    ["0", "-1", "101", "invalid", "1.5"],
)
def test_invalid_history_limit(client, limit):
    response = client.get(f"/api/audits?limit={limit}")

    assert response.status_code == 400


@pytest.mark.parametrize(
    "path",
    ["/api/audits", "/api/audits/example"],
)
def test_history_disabled_by_default(path, repository):
    app = create_app(
        {
            "TESTING": True,
            "AUDIT_REPOSITORY": repository,
        }
    )

    response = app.test_client().get(path)

    assert response.status_code == 404


@pytest.mark.parametrize(
    "path",
    ["/api/audits", "/api/audits/example"],
)
def test_repository_unavailable(path):
    app = create_app(
        {
            "TESTING": True,
            "HISTORY_ENABLED": True,
        }
    )

    response = app.test_client().get(path)

    assert response.status_code == 503


@pytest.mark.parametrize(
    "path",
    ["/api/audits", "/api/audits/example"],
)
def test_repository_failure(path):
    repository = Mock()
    repository.list_recent.side_effect = RuntimeError("Database unavailable")
    repository.get_by_id.side_effect = RuntimeError("Database unavailable")

    app = create_app(
        {
            "TESTING": True,
            "HISTORY_ENABLED": True,
            "AUDIT_REPOSITORY": repository,
        }
    )

    response = app.test_client().get(path)

    assert response.status_code == 503
    assert "Database unavailable" not in response.get_data(as_text=True)
