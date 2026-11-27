
from typing import Any, Protocol


class AIProvider(Protocol):
    """Common contract for AI providers."""

    def generate(self, prompt: str) -> str:
        """Generate an AI response from the given prompt."""
        ...

    def generate_structured(
        self, prompt: str, schema: dict[str, Any]
    ) -> str:
        """Generate a response matching a JSON schema."""
        ...
