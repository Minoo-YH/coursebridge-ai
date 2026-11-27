
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


SourceText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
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


class AuditRequest(BaseModel):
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

