from datetime import UTC
from uuid import UUID

import pytest
from pydantic import ValidationError

from backend.schemas.persistence import (
    AuditRecord,
    WorkloadSnapshot,
)


@pytest.fixture
def workload():
    return WorkloadSnapshot(
        expected_hours=135,
        actual_hours=161,
        difference_hours=26,
        deviation_percentage=19.26,
        status="overloaded",
    )


@pytest.fixture
def audit_record(workload):
    return AuditRecord(
        ects=5,
        workload=workload,
        mode="live-ai",
    )


def test_valid_audit_record(audit_record):
    assert audit_record.ects == 5
    assert audit_record.workload.actual_hours == 161
    assert audit_record.mode == "live-ai"


def test_unique_audit_id(workload):
    first = AuditRecord(
        ects=5,
        workload=workload,
        mode="live-ai",
    )

    second = AuditRecord(
        ects=5,
        workload=workload,
        mode="live-ai",
    )

    assert first.audit_id != second.audit_id
    assert UUID(first.audit_id).version == 4


def test_timestamp_is_utc(audit_record):
    assert audit_record.created_at.tzinfo == UTC


def test_default_schema_version(audit_record):
    assert audit_record.schema_version == 1


def test_default_findings(audit_record):
    assert audit_record.findings == []


@pytest.mark.parametrize("ects", [0, -1, 61])
def test_invalid_ects(workload, ects):
    with pytest.raises(ValidationError):
        AuditRecord(
            ects=ects,
            workload=workload,
            mode="live-ai",
        )


def test_invalid_mode(workload):
    with pytest.raises(ValidationError):
        AuditRecord(
            ects=5,
            workload=workload,
            mode="invalid",
        )


def test_frozen_record(audit_record):
    with pytest.raises(ValidationError):
        audit_record.ects = 10


def test_serialization_round_trip(audit_record):
    serialized = audit_record.model_dump_json()

    restored = AuditRecord.model_validate_json(serialized)

    assert restored == audit_record


def test_extra_fields_rejected(workload):
    with pytest.raises(ValidationError):
        AuditRecord(
            ects=5,
            workload=workload,
            mode="live-ai",
            unknown_field="invalid",
        )
        