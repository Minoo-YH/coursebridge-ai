from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class CourseMetadata(BaseModel):
    """Represent Finnish higher education course metadata."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        str_strip_whitespace=True,
    )

    course_name: str = Field(
        min_length=1,
        max_length=200,
    )

    course_code: str | None = Field(
        default=None,
        min_length=1,
        max_length=50,
    )

    academic_year: str | None = Field(
        default=None,
        pattern=r"^\d{4}-\d{4}$",
    )

    grading_scale: Literal[
        "0-5",
        "pass-fail",
        "unspecified",
    ] = "unspecified"
