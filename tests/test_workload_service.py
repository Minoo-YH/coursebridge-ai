
from dataclasses import FrozenInstanceError

import pytest

from backend.services.workload_service import WorkloadService


def test_workload_calculation():
    result = WorkloadService().calculate(5, 36, 48, 40, 37)

    assert result.expected_hours == 135
    assert result.actual_hours == 161
    assert result.difference_hours == 26
    assert result.deviation_percentage == 19.26
    assert result.status == "overloaded"


@pytest.mark.parametrize(
    "hours, expected_status",
    [
        (100, "underloaded"),
        (135, "balanced"),
        (161, "overloaded"),
        (121.5, "balanced"),
        (148.5, "balanced"),
    ],
)
def test_workload_classification(hours, expected_status):
    result = WorkloadService().calculate(5, hours, 0, 0, 0)

    assert result.status == expected_status


@pytest.mark.parametrize(
    "ects",
    [0, -5, float("inf"), float("nan")],
)
def test_invalid_ects(ects):
    with pytest.raises(ValueError):
        WorkloadService().calculate(ects, 10, 10, 10, 10)


@pytest.mark.parametrize(
    "hours",
    [-1, float("inf"), float("nan")],
)
def test_invalid_workload_hours(hours):
    with pytest.raises(ValueError):
        WorkloadService().calculate(5, hours, 0, 0, 0)


def test_zero_workload():
    result = WorkloadService().calculate(5, 0, 0, 0, 0)

    assert result.actual_hours == 0
    assert result.deviation_percentage == -100
    assert result.status == "underloaded"


def test_workload_result_is_immutable():
    result = WorkloadService().calculate(5, 36, 48, 40, 37)

    with pytest.raises(FrozenInstanceError):
        result.status = "balanced"
