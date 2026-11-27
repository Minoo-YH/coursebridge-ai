
import pytest
from pydantic import ValidationError

from backend.schemas.audit import AuditRequest


@pytest.fixture
def valid_payload():
    return {
        "ects": 5,
        "hours": [36, 48, 40, 37],
        "sources": {
            "outcomes": "Learn Python",
            "materials": "Python lectures",
            "exam": "Written exam",
        },
    }


def test_valid_audit_request(valid_payload):
    result = AuditRequest.model_validate(valid_payload)

    assert result.ects == 5
    assert result.hours == [36, 48, 40, 37]
    assert result.sources.exam == "Written exam"


@pytest.mark.parametrize(
    "ects",
    [0, -1, 61, float("inf"), float("nan")],
)
def test_invalid_ects(valid_payload, ects):
    valid_payload["ects"] = ects

    with pytest.raises(ValidationError):
        AuditRequest.model_validate(valid_payload)


@pytest.mark.parametrize(
    "hours",
    [
        [],
        [10, 20, 30],
        [10, 20, 30, 40, 50],
        [-1, 20, 30, 40],
        [2001, 20, 30, 40],
        [float("inf"), 20, 30, 40],
        [float("nan"), 20, 30, 40],
    ],
)
def test_invalid_hours(valid_payload, hours):
    valid_payload["hours"] = hours

    with pytest.raises(ValidationError):
        AuditRequest.model_validate(valid_payload)


@pytest.mark.parametrize(
    "field",
    ["outcomes", "materials", "exam"],
)
def test_missing_source(valid_payload, field):
    del valid_payload["sources"][field]

    with pytest.raises(ValidationError):
        AuditRequest.model_validate(valid_payload)


@pytest.mark.parametrize(
    "content",
    ["", "   ", "a" * 12001, 123],
)
def test_invalid_source_content(valid_payload, content):
    valid_payload["sources"]["exam"] = content

    with pytest.raises(ValidationError):
        AuditRequest.model_validate(valid_payload)


def test_unknown_request_field(valid_payload):
    valid_payload["unexpected"] = True

    with pytest.raises(ValidationError):
        AuditRequest.model_validate(valid_payload)


def test_unknown_source_field(valid_payload):
    valid_payload["sources"]["unexpected"] = "Unknown"

    with pytest.raises(ValidationError):
        AuditRequest.model_validate(valid_payload)


def test_json_serialization(valid_payload):
    result = AuditRequest.model_validate(valid_payload)

    restored = AuditRequest.model_validate_json(
        result.model_dump_json()
    )

    assert restored == result
def test_preserve_original_source_text(valid_payload):
    original = "  Python exam instructions.\n"
    valid_payload["sources"]["exam"] = original

    result = AuditRequest.model_validate(valid_payload)

    assert result.sources.exam == original
