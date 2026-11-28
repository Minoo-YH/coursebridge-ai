from datetime import UTC, datetime
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from backend.schemas.course import CourseMetadata
from backend.schemas.finding import AuditFinding


def utc_now_ms() -> datetime:
    now = datetime.now(UTC)
    return now.replace(microsecond=(now.microsecond // 1000) * 1000)


class WorkloadSnapshot(BaseModel):
    """Represent calculated course workload."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    expected_hours: float = Field(gt=0)
    actual_hours: float = Field(ge=0)
    difference_hours: float
    deviation_percentage: float
    status: Literal[
        "balanced",
        "overloaded",
        "underloaded",
    ]


class AuditRecord(BaseModel):
    """Represent a persisted curriculum audit."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    audit_id: str = Field(default_factory=lambda: str(uuid4()))

    created_at: datetime = Field(default_factory=utc_now_ms)

    course: CourseMetadata | None = None
    ects: float = Field(gt=0, le=60)
    workload: WorkloadSnapshot
    findings: list[AuditFinding] = Field(default_factory=list)

    mode: Literal["live-ai", "calculation-only"]

    schema_version: Literal[1] = 1
