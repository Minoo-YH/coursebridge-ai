
import os
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import types


class GeminiProvider:
    """Adapter for the Google Gemini API."""

    def __init__(self) -> None:
        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")
        self.model = os.getenv(
            "GEMINI_MODEL", "gemini-3.5-flash"
        )

        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing")

        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=30_000,
                retry_options=types.HttpRetryOptions(attempts=1),
            ),
        )

    def generate(self, prompt: str) -> str:
        """Generate a response using Gemini."""
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response")

        return response.text

    def generate_structured(
        self, prompt: str, schema: dict[str, Any]
    ) -> str:
        """Generate JSON using native Gemini structured output."""
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_json_schema=schema,
                thinking_config=types.ThinkingConfig(
                    thinking_level=types.ThinkingLevel.LOW,
                ),
            ),
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response")

        return response.text
