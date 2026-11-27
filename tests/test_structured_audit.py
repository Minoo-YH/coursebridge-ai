import json

import pytest
from pydantic import ValidationError

from backend.providers.mock import MockProvider
from backend.schemas.audit import CourseSources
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
    raw = json.dumps({"findings": [make_finding(sources.exam), make_finding("Fake quote")]})
    result = AuditService(MockProvider(raw)).analyze_structured(sources)
    assert len(result.findings) == 1
    assert result.findings[0].quote == sources.exam
