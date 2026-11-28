from uuid import uuid4

import pytest

from backend.database.mongodb import MongoDBConnection
from backend.repositories.mongodb import MongoDBAuditRepository
from backend.schemas.persistence import AuditRecord, WorkloadSnapshot


@pytest.mark.integration
def test_mongodb_persistence_round_trip():
    connection = MongoDBConnection()

    collection = connection.get_database()[f"test_audits_{uuid4().hex}"]

    repository = MongoDBAuditRepository(collection)

    try:
        record = AuditRecord(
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

        saved = repository.save(record)
        retrieved = repository.get_by_id(record.audit_id)

        assert saved == record
        assert retrieved == record
        assert collection.count_documents({}) == 1

    finally:
        try:
            collection.drop()
        finally:
            connection.close()


@pytest.fixture
def mongo_repository():
    connection = MongoDBConnection()
    collection = connection.get_database()[f"test_audits_{uuid4().hex}"]

    try:
        yield MongoDBAuditRepository(collection)
    finally:
        try:
            collection.drop()
        finally:
            connection.close()


@pytest.fixture
def audit_record():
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


@pytest.mark.integration
def test_duplicate_audit(mongo_repository, audit_record):
    mongo_repository.save(audit_record)

    with pytest.raises(ValueError, match="Audit ID already exists"):
        mongo_repository.save(audit_record)


@pytest.mark.integration
def test_missing_audit(mongo_repository):
    assert mongo_repository.get_by_id("missing-id") is None


@pytest.mark.integration
def test_recent_audits_limit(mongo_repository, audit_record):
    mongo_repository.save(audit_record)

    second = audit_record.model_copy(update={"audit_id": str(uuid4())})

    mongo_repository.save(second)

    assert len(mongo_repository.list_recent()) == 2
    assert len(mongo_repository.list_recent(limit=1)) == 1


@pytest.mark.integration
def test_recent_audits_order(mongo_repository, audit_record):
    from datetime import timedelta

    newer = audit_record.model_copy(
        update={
            "audit_id": str(uuid4()),
            "created_at": (audit_record.created_at + timedelta(seconds=1)),
        }
    )

    mongo_repository.save(newer)
    mongo_repository.save(audit_record)

    assert mongo_repository.list_recent() == [
        newer,
        audit_record,
    ]


@pytest.mark.integration
@pytest.mark.parametrize("limit", [0, -1, 101])
def test_invalid_limit(mongo_repository, limit):
    with pytest.raises(
        ValueError,
        match="Limit must be between 1 and 100",
    ):
        mongo_repository.list_recent(limit=limit)
