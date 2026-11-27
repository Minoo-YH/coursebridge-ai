import pytest

from backend.schemas.audit import CourseSources
from backend.schemas.finding import AuditFinding, AuditResponse
from backend.services.evidence_service import EvidenceService


@pytest.fixture
def sources():
    return CourseSources(
        outcomes="Learn Python programming.",
        materials="Python lectures and exercises.",
        exam="Exam chapters will be announced later.",
    )


@pytest.mark.parametrize(
    "source, quote, accepted",
    [
        ("exam", "Exam chapters will be announced later.", True),
        ("exam", "chapters will be announced", True),
        ("exam", "Chapters 1-5 are included.", False),
        ("materials", "Exam chapters will be announced later.", False),
        ("exam", " ", False),
        ("outcomes", "Learn Python programming.", True),
        ("exam", "EXAM CHAPTERS", False),
    ],
)
def test_evidence_verification(sources, source, quote, accepted):
    finding = AuditFinding(
        category="Assessment clarity",
        summary="Example finding",
        source=source,
        quote=quote,
        action="Review course documentation",
    )
    response = AuditResponse(findings=[finding])
    result = EvidenceService().verify(response, sources)

    assert len(result.findings) == int(accepted)


def test_empty_findings(sources):
    response = AuditResponse(findings=[])
    result = EvidenceService().verify(response, sources)

    assert result.findings == []
