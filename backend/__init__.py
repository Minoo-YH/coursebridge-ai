import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from flask import Flask

from backend.database.mongodb import MongoDBConnection
from backend.providers.base import AIProvider
from backend.providers.gemini import GeminiProvider
from backend.repositories.base import AuditRepository
from backend.repositories.mongodb import MongoDBAuditRepository
from backend.security import limiter, rate_limit_exceeded


def create_ai_provider() -> AIProvider | None:
    """Create the configured AI provider when credentials exist."""
    load_dotenv()

    if not os.getenv("GEMINI_API_KEY"):
        return None

    return GeminiProvider()


def create_audit_repository(connection: MongoDBConnection) -> AuditRepository:
    """Create the MongoDB implementation of the audit repository."""
    return MongoDBAuditRepository(connection.get_database()["audits"])


def configure_persistence(app: Flask) -> None:
    """Configure the audit repository and database connection."""
    if app.config["AUDIT_REPOSITORY"] is not None:
        return

    if not app.config["PERSISTENCE_ENABLED"]:
        return

    connection = MongoDBConnection()
    app.extensions["mongodb_connection"] = connection
    app.config["AUDIT_REPOSITORY"] = create_audit_repository(connection)


def close_persistence(app: Flask) -> None:
    """Release the application-owned database connection."""
    connection = app.extensions.pop("mongodb_connection", None)
    if connection is not None:
        connection.close()
        app.config["AUDIT_REPOSITORY"] = None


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
        AUDIT_REPOSITORY=None,
        PERSISTENCE_ENABLED=False,
        HISTORY_ENABLED=False,
    )

    if config is not None:
        app.config.update(config)

    app.config.setdefault("RATELIMIT_ENABLED", os.getenv("DEMO_RATE_LIMIT_ENABLED", "false").lower() == "true")
    limiter.init_app(app)
    app.register_error_handler(429, rate_limit_exceeded)
    configure_persistence(app)

    from backend.api.routes import api_bp

    app.register_blueprint(api_bp)

    return app
