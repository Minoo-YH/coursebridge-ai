from types import SimpleNamespace

from backend.providers import gemini
from backend.providers.gemini import GeminiProvider


def test_provider_configures_timeout_single_attempt_and_low_thinking(
    monkeypatch,
):
    monkeypatch.setenv("GEMINI_API_KEY", "unit-test-key")
    monkeypatch.setattr(gemini, "load_dotenv", lambda: None)
    client_options = {}
    request_options = {}

    def fake_generate_content(**kwargs):
        request_options.update(kwargs)
        return SimpleNamespace(text='{"findings":[]}')

    def fake_client(**kwargs):
        client_options.update(kwargs)
        return SimpleNamespace(
            models=SimpleNamespace(generate_content=fake_generate_content)
        )

    monkeypatch.setattr(gemini.genai, "Client", fake_client)
    provider = GeminiProvider()

    provider.generate_structured("test prompt", {"type": "object"})

    http_options = client_options["http_options"]
    assert http_options.timeout == 30_000
    assert http_options.retry_options.attempts == 1
    config = request_options["config"]
    assert config.response_mime_type == "application/json"
    assert config.thinking_config.thinking_level == gemini.types.ThinkingLevel.LOW
