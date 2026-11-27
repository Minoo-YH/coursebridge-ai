
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class WorkloadResult:
    """Immutable result of a workload analysis."""

    expected_hours: float
    actual_hours: float
    difference_hours: float
    deviation_percentage: float
    status: str


class WorkloadService:
    """Calculate and evaluate academic workload."""

    HOURS_PER_ECTS = 27
    TOLERANCE_PERCENTAGE = 10

    def calculate(
        self,
        ects: float,
        lecture_hours: float,
        assignment_hours: float,
        self_study_hours: float,
        exam_hours: float,
    ) -> WorkloadResult:

        if not isfinite(ects) or ects <= 0:
            raise ValueError("ECTS must be positive and finite")

        hours = [
            lecture_hours,
            assignment_hours,
            self_study_hours,
            exam_hours,
        ]

        if any(not isfinite(h) or h < 0 for h in hours):
            raise ValueError("Workload hours must be finite and non-negative")

        expected = ects * self.HOURS_PER_ECTS
        actual = sum(hours)
        difference = actual - expected
        deviation = difference / expected * 100

        if deviation > self.TOLERANCE_PERCENTAGE:
            status = "overloaded"
        elif deviation < -self.TOLERANCE_PERCENTAGE:
            status = "underloaded"
        else:
            status = "balanced"

        return WorkloadResult(
            expected_hours=round(expected, 2),
            actual_hours=round(actual, 2),
            difference_hours=round(difference, 2),
            deviation_percentage=round(deviation, 2),
            status=status,
        )

