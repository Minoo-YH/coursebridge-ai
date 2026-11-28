from datetime import UTC, datetime, timedelta

import pytest

from backend.repositories.base import AuditRepository
from backend.repositories.memory import InMemoryAuditRepository
from backend.schemas.persistence import AuditRecord, WorkloadSnapshot


@pytest.fixture
def repository() -> AuditRepository:
    return InMemoryAuditRepository()


@pytest.fixture
def record():
    return AuditRecord(
        ects=5,
        workload=WorkloadSnapshot(
            expected_hours=135,
            actual_hours=161,
            difference_hours=26,
            deviation_percentage=19.26,
            status="overloaded",
        ),
        mode="live-ai",
    )


def test_save_record(repository, record):
    saved = repository.save(record)

    assert saved == record


def test_get_by_id(repository, record):
    repository.save(record)

    assert repository.get_by_id(record.audit_id) == record


def test_missing_record(repository):
    assert repository.get_by_id("missing-id") is None


def test_duplicate_id(repository, record):
    repository.save(record)

    with pytest.raises(ValueError, match="Audit ID already exists"):
        repository.save(record)


def test_empty_repository(repository):
    assert repository.list_recent() == []


def test_recent_order(repository, record):
    now = datetime.now(UTC)

    older = record.model_copy(
        update={"audit_id": "older", "created_at": now}
    )

    newer = record.model_copy(
        update={
            "audit_id": "newer",
            "created_at": now + timedelta(seconds=1),
        }
    )

    repository.save(older)
    repository.save(newer)

    assert repository.list_recent() == [newer, older]


def test_limit(repository, record):
    repository.save(record)
    repository.save(
        record.model_copy(update={"audit_id": "second"})
    )

    assert len(repository.list_recent(limit=1)) == 1


@pytest.mark.parametrize("limit", [0, -1, 101])
def test_invalid_limit(repository, limit):
    with pytest.raises(ValueError):
        repository.list_recent(limit=limit)


def test_defensive_copy(repository, record):
    saved = repository.save(record)
    retrieved = repository.get_by_id(record.audit_id)

    assert retrieved is not None
    assert saved is not record
    assert retrieved is not saved
    assert retrieved.findings is not record.findings
    