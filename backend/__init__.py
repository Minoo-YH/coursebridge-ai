
from pathlib import Path
from typing import Any

from flask import Flask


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
    )

    if config is not None:
        app.config.update(config)

    from backend.api.routes import api_bp

    app.register_blueprint(api_bp)

    return app

