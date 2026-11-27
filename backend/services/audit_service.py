from backend.providers.base import AIProvider


class AuditService:
    """Orchestrate AI-powered course analysis."""

    def __init__(self, provider: AIProvider) -> None:
        self._provider = provider

    def analyze(self, course_content: str) -> str:
        """Analyze course content using the injected provider."""

        if not course_content.strip():
            raise ValueError("Course content cannot be empty")

        prompt = (
            "You are a higher education curriculum auditor.\n"
            "Analyze the provided course information.\n"
            "Identify workload, learning outcome, and "
            "assessment clarity issues.\n"
            "Base your findings only on the provided evidence.\n"
            "Do not invent missing information.\n"
            "Clearly distinguish facts from recommendations.\n\n"
            f"Course information:\n{course_content}"
        )

        return self._provider.generate(prompt)