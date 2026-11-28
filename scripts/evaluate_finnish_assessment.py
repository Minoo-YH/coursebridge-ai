from backend.providers.gemini import GeminiProvider
from backend.schemas.audit import CourseSources
from backend.schemas.course import CourseMetadata
from backend.services.audit_service import AuditService


def main() -> None:
    course = CourseMetadata(
        course_name="Python Programming",
        course_code="ICT101",
        academic_year="2026-2027",
        grading_scale="0-5",
    )

    sources = CourseSources(
        outcomes=(
            "Students can implement object-oriented programs "
            "using inheritance and polymorphism."
        ),
        materials=(
            "Week 1: Variables and data types.\n"
            "Week 2: Conditions and loops.\n"
            "Week 3: Functions and lists."
        ),
        exam=(
            "The course uses a grading scale from 0 to 5.\n"
            "Exam chapters will be announced later.\n"
            "The examination format has not been confirmed.\n"
            "Detailed grading criteria will be published later."
        ),
    )

    provider = GeminiProvider()
    service = AuditService(provider)

    result = service.analyze_structured(
        sources,
        course=course,
    )

    print("=" * 60)
    print("COURSEBRIDGE AI")
    print("FINNISH ASSESSMENT EVALUATION")
    print("=" * 60)

    print(f"\nModel: {provider.model}")
    print(f"Course: {course.course_name}")
    print(f"Grading scale: {course.grading_scale}")
    print(f"Verified findings: {len(result.findings)}")

    for index, finding in enumerate(result.findings, start=1):
        print(f"\nFinding {index}")
        print("-" * 60)
        print(f"Category: {finding.category}")
        print(f"Observation: {finding.summary}")
        print(f"Source: {finding.source}")
        print(f"Evidence: {finding.quote}")
        print(f"Recommendation: {finding.action}")

    print("\n" + "=" * 60)
    print("LIVE EVALUATION COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
