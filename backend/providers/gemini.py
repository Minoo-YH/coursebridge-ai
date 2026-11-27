
import os

from dotenv import load_dotenv
from google import genai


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

        self.client = genai.Client(api_key=api_key)

    def generate(self, prompt: str) -> str:
        """Generate a response using Gemini."""
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response")

        return response.text
