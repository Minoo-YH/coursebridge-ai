
import pytest

from backend.providers.mock import MockProvider
from backend.services.audit_service import AuditService


def test_audit_returns_provider_response():
    provider = MockProvider("Course audit completed")
    service = AuditService(provider)

    result = service.analyze("Python course, 5 ECTS")

    assert result == "Course audit completed"


def test_audit_includes_course_content_in_prompt():
    provider = MockProvider()
    service = AuditService(provider)

    content = "Python course, 5 ECTS"
    service.analyze(content)

    assert len(provider.prompts) == 1
    assert content in provider.prompts[0]


def test_audit_requires_evidence_based_analysis():
    provider = MockProvider()
    service = AuditService(provider)

    service.analyze("Python course")

    assert "Do not invent missing information" in provider.prompts[0]


@pytest.mark.parametrize("content", ["", " ", "\n", "\t"])
def test_audit_rejects_empty_content(content):
    provider = MockProvider()
    service = AuditService(provider)

    with pytest.raises(ValueError, match="Course content cannot be empty"):
        service.analyze(content)

    assert provider.prompts == []


def test_audit_supports_interchangeable_providers():
    first = AuditService(MockProvider("First response"))
    second = AuditService(MockProvider("Second response"))

    assert first.analyze("Python course") == "First response"
    assert second.analyze("Python course") == "Second response"

