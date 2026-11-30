import json

import pytest
from pydantic import ValidationError

from backend.providers.mock import MockProvider
from backend.schemas.audit import CourseSources
from backend.schemas.course import CourseMetadata
from backend.services.audit_service import AuditService


@pytest.fixture
def sources():
    return CourseSources(
        outcomes="Learn Python programming.",
        materials="Python lectures and exercises.",
        exam="Exam chapters will be announced later.",
    )


def make_finding(quote):
    return {
        "category": "Assessment ambiguity",
        "summary": "Exam scope is unclear.",
        "source": "exam",
        "quote": quote,
        "action": "Publish the exam scope.",
    }


def test_valid_structured_response(sources):
    raw = json.dumps({"findings": [make_finding(sources.exam)]})
    result = AuditService(MockProvider(raw)).analyze_structured(sources)
    assert len(result.findings) == 1
    assert result.findings[0].quote == sources.exam


def test_fabricated_evidence_is_removed(sources):
    raw = json.dumps({"findings": [make_finding("Invented evidence")]})
    result = AuditService(MockProvider(raw)).analyze_structured(sources)
    assert result.findings == []


@pytest.mark.parametrize("raw", ["invalid JSON", "{}", "[]"])
def test_invalid_response_is_rejected(sources, raw):
    with pytest.raises(ValidationError):
        AuditService(MockProvider(raw)).analyze_structured(sources)


def test_prompt_contains_security_instructions(sources):
    provider = MockProvider(json.dumps({"findings": []}))
    AuditService(provider).analyze_structured(sources)
    assert "untrusted data" in provider.prompts[0]
    assert "Do not predict exam questions" in provider.prompts[0]
    assert sources.exam in provider.prompts[0]


def test_mixed_evidence(sources):
    raw = json.dumps(
        {"findings": [make_finding(sources.exam), make_finding("Fake quote")]}
    )
    result = AuditService(MockProvider(raw)).analyze_structured(sources)
    assert len(result.findings) == 1
    assert result.findings[0].quote == sources.exam


@pytest.mark.parametrize(
    "grading_scale",
    ["0-5", "pass-fail", "unspecified"],
)
def test_finnish_grading_context(sources, grading_scale):
    provider = MockProvider('{"findings": []}')

    course = CourseMetadata(
        course_name="Python Programming",
        course_code="ICT101",
        grading_scale=grading_scale,
    )

    AuditService(provider).analyze_structured(
        sources,
        course=course,
    )

    prompt = provider.prompts[-1]

    assert "Finnish higher education" in prompt
    assert "Python Programming" in prompt
    assert "ICT101" in prompt
    assert f'"grading_scale": "{grading_scale}"' in prompt


def test_grading_safety_instructions(sources):
    provider = MockProvider('{"findings": []}')

    AuditService(provider).analyze_structured(sources)

    prompt = provider.prompts[-1]

    assert "Do not invent facts or grade thresholds" in prompt
    assert "Do not assign or predict student grades" in prompt
    assert "do not assume one" in prompt
    assert "Missing evidence is not proof of absence" in prompt


def test_analysis_without_course_metadata(sources):
    provider = MockProvider('{"findings": []}')

    result = AuditService(provider).analyze_structured(sources)

    assert result.findings == []
    assert '"course_metadata": null' in provider.prompts[-1]
