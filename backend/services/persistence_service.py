from dataclasses import asdict
from typing import Literal

from backend.repositories.base import AuditRepository
from backend.schemas.course import CourseMetadata
from backend.schemas.finding import AuditFinding
from backend.schemas.persistence import AuditRecord, WorkloadSnapshot
from backend.services.workload_service import WorkloadResult


class AuditPersistenceService:
    """Coordinate the persistence of curriculum audit results."""

    def __init__(self, repository: AuditRepository) -> None:
        self._repository = repository

    def save_audit(
        self,
        ects: float,
        workload: WorkloadResult,
        findings: list[AuditFinding],
        mode: Literal["live-ai", "calculation-only"],
        course: CourseMetadata | None = None,
    ) -> AuditRecord:
        snapshot = WorkloadSnapshot.model_validate(asdict(workload))

        record = AuditRecord(
            course=course,
            ects=ects,
            workload=snapshot,
            findings=findings,
            mode=mode,
        )

        return self._repository.save(record)
