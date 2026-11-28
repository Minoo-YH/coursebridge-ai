import pytest
from pydantic import ValidationError

from backend.schemas.course import CourseMetadata


def test_valid_course_metadata():
    course = CourseMetadata(
        course_name="Python Programming",
        course_code="ICT101",
        academic_year="2026-2027",
        grading_scale="0-5",
    )

    assert course.course_name == "Python Programming"
    assert course.course_code == "ICT101"
    assert course.academic_year == "2026-2027"
    assert course.grading_scale == "0-5"


@pytest.mark.parametrize(
    "grading_scale",
    ["0-5", "pass-fail", "unspecified"],
)
def test_supported_grading_scales(grading_scale):
    course = CourseMetadata(
        course_name="Python Programming",
        grading_scale=grading_scale,
    )

    assert course.grading_scale == grading_scale


@pytest.mark.parametrize(
    "grading_scale",
    ["A-F", "0-20", "0-100", "1-10"],
)
def test_unsupported_grading_scales(grading_scale):
    with pytest.raises(ValidationError):
        CourseMetadata(
            course_name="Python Programming",
            grading_scale=grading_scale,
        )


def test_optional_metadata():
    course = CourseMetadata(
        course_name="Python Programming",
    )

    assert course.course_code is None
    assert course.academic_year is None
    assert course.grading_scale == "unspecified"


@pytest.mark.parametrize("name", ["", " ", "   ", "\n"])
def test_invalid_course_name(name):
    with pytest.raises(ValidationError):
        CourseMetadata(course_name=name)


def test_whitespace_normalization():
    course = CourseMetadata(
        course_name="  Python Programming  ",
        course_code="  ICT101  ",
    )

    assert course.course_name == "Python Programming"
    assert course.course_code == "ICT101"


@pytest.mark.parametrize(
    "year",
    ["2026", "26-27", "2026/2027"],
)
def test_invalid_academic_year(year):
    with pytest.raises(ValidationError):
        CourseMetadata(
            course_name="Python Programming",
            academic_year=year,
        )


def test_metadata_is_immutable():
    course = CourseMetadata(
        course_name="Python Programming",
    )

    with pytest.raises(ValidationError):
        course.course_name = "Another Course"


def test_unknown_fields_are_rejected():
    with pytest.raises(ValidationError):
        CourseMetadata(
            course_name="Python Programming",
            unknown_field="invalid",
        )


def test_serialization_roundtrip():
    course = CourseMetadata(
        course_name="Python Programming",
        course_code="ICT101",
        grading_scale="0-5",
    )

    restored = CourseMetadata.model_validate_json(course.model_dump_json())

    assert restored == course
