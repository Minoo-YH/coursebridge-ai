from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
)

from backend.schemas.course import CourseMetadata

SourceText = Annotated[
    str,
    StringConstraints(
        min_length=1,
        max_length=12000,
    ),
]

WorkloadHours = Annotated[
    float,
    Field(ge=0, le=2000, allow_inf_nan=False),
]


class CourseSources(BaseModel):
    """Source documents required for a course audit."""

    model_config = ConfigDict(extra="forbid")

    outcomes: SourceText
    materials: SourceText
    exam: SourceText

    @field_validator("outcomes", "materials", "exam")
    @classmethod
    def validate_source_text(cls, value: str) -> str:
        """Reject blank documents while preserving original evidence."""
        if not value.strip():
            raise ValueError("Source text cannot be blank")

        return value


class AuditRequest(BaseModel):
    course: CourseMetadata | None = None
    """Validated input contract for the audit API."""

    model_config = ConfigDict(extra="forbid")

    ects: Annotated[
        float,
        Field(gt=0, le=60, allow_inf_nan=False),
    ]

    hours: Annotated[
        list[WorkloadHours],
        Field(min_length=4, max_length=4),
    ]

    sources: CourseSources
