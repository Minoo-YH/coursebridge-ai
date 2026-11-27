
from typing import Protocol


class AIProvider(Protocol):
    """Common contract for AI providers."""

    def generate(self, prompt: str) -> str:
        """Generate an AI response from the given prompt."""
        ...

