
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from flask import Flask

from backend.providers.base import AIProvider
from backend.providers.gemini import GeminiProvider


def create_ai_provider() -> AIProvider | None:
    """Create the configured AI provider when credentials exist."""
    load_dotenv()

    if not os.getenv("GEMINI_API_KEY"):
        return None

    return GeminiProvider()


def create_app(config: dict[str, Any] | None = None) -> Flask:
    """Create and configure the Flask application."""
    root = Path(__file__).resolve().parent.parent

    app = Flask(
        __name__,
        template_folder=str(root / "templates"),
        static_folder=str(root / "static"),
    )

    app.config.from_mapping(
        MAX_CONTENT_LENGTH=128 * 1024,
        AI_PROVIDER_FACTORY=create_ai_provider,
    )

    if config is not None:
        app.config.update(config)

    from backend.api.routes import api_bp

    app.register_blueprint(api_bp)

    return app

