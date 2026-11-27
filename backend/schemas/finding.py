from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AuditFinding(BaseModel):
    """An evidence-based curriculum audit finding."""

    model_config = ConfigDict(extra="forbid")

    category: str = Field(min_length=1)
    summary: str = Field(min_length=1)
    source: Literal["outcomes", "materials", "exam"]
    quote: str = Field(min_length=1)
    action: str = Field(min_length=1)


class AuditResponse(BaseModel):
    """Structured AI analysis response."""

    model_config = ConfigDict(extra="forbid")

    findings: list[AuditFinding]
