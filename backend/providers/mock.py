from typing import Any


class MockProvider:
    """Deterministic AI provider for automated testing."""

    def __init__(self, response: str = "Mock AI response") -> None:
        self.response = response
        self.prompts: list[str] = []

    def generate(self, prompt: str) -> str:
        """Return a predefined response and record the prompt."""
        self.prompts.append(prompt)
        return self.response

    def generate_structured(
        self, prompt: str, schema: dict[str, Any]
    ) -> str:
        """Return a predefined structured response for testing."""
        return self.generate(prompt)
