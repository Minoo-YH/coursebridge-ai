import pytest

from backend.repositories.memory import InMemoryAuditRepository
from backend.schemas.finding import AuditFinding
from backend.services.persistence_service import AuditPersistenceService
from backend.services.workload_service import WorkloadService


@pytest.fixture
def repository():
    return InMemoryAuditRepository()


@pytest.fixture
def service(repository):
    return AuditPersistenceService(repository)


@pytest.fixture
def workload():
    return WorkloadService().calculate(5, 36, 48, 40, 37)


def test_save_audit(service, repository, workload):
    record = service.save_audit(
        ects=5,
        workload=workload,
        findings=[],
        mode="calculation-only",
    )

    assert repository.get_by_id(record.audit_id) == record


def test_workload_snapshot_mapping(service, workload):
    record = service.save_audit(
        ects=5,
        workload=workload,
        findings=[],
        mode="calculation-only",
    )

    assert record.workload.expected_hours == 135
    assert record.workload.actual_hours == 161
    assert record.workload.difference_hours == 26
    assert record.workload.deviation_percentage == 19.26
    assert record.workload.status == "overloaded"


def test_preserve_ai_findings(service, repository, workload):
    finding = AuditFinding(
        category="assessment_ambiguity",
        summary="Exam scope is unclear.",
        source="exam",
        quote="Chapters will be announced later.",
        action="Publish the exam scope in advance.",
    )

    record = service.save_audit(
        ects=5,
        workload=workload,
        findings=[finding],
        mode="live-ai",
    )

    saved = repository.get_by_id(record.audit_id)

    assert saved is not None
    assert saved.findings == [finding]
    assert saved.mode == "live-ai"


def test_each_audit_has_unique_identity(service, workload):
    first = service.save_audit(5, workload, [], "calculation-only")

    second = service.save_audit(5, workload, [], "calculation-only")

    assert first.audit_id != second.audit_id


def test_repository_failure_is_propagated(service, repository, workload, monkeypatch):
    def fail(record):
        raise RuntimeError("Database unavailable")

    monkeypatch.setattr(repository, "save", fail)

    with pytest.raises(
        RuntimeError,
        match="Database unavailable",
    ):
        service.save_audit(5, workload, [], "calculation-only")
