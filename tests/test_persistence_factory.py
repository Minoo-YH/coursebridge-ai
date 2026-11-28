from backend import create_app
from backend.repositories.memory import InMemoryAuditRepository


def test_persistence_disabled_by_default():
    app = create_app({"TESTING": True})

    assert app.config["AUDIT_REPOSITORY"] is None
    assert "mongodb_connection" not in app.extensions


def test_injected_repository_is_preserved():
    repository = InMemoryAuditRepository()

    app = create_app(
        {
            "TESTING": True,
            "AUDIT_REPOSITORY": repository,
        }
    )

    assert app.config["AUDIT_REPOSITORY"] is repository
    assert "mongodb_connection" not in app.extensions


def test_injected_repository_takes_priority():
    repository = InMemoryAuditRepository()

    app = create_app(
        {
            "TESTING": True,
            "PERSISTENCE_ENABLED": True,
            "AUDIT_REPOSITORY": repository,
        }
    )

    assert app.config["AUDIT_REPOSITORY"] is repository
    assert "mongodb_connection" not in app.extensions


def test_enabled_persistence_creates_repository(monkeypatch):
    from unittest.mock import MagicMock

    from backend.repositories.mongodb import MongoDBAuditRepository

    connection = MagicMock()

    monkeypatch.setattr(
        "backend.MongoDBConnection",
        lambda: connection,
    )

    app = create_app(
        {
            "TESTING": True,
            "PERSISTENCE_ENABLED": True,
        }
    )

    assert isinstance(
        app.config["AUDIT_REPOSITORY"],
        MongoDBAuditRepository,
    )

    assert app.extensions["mongodb_connection"] is connection

    connection.get_database.assert_called_once()


def test_close_persistence_releases_connection(monkeypatch):
    from unittest.mock import MagicMock

    from backend import close_persistence

    connection = MagicMock()

    monkeypatch.setattr(
        "backend.MongoDBConnection",
        lambda: connection,
    )

    app = create_app(
        {
            "TESTING": True,
            "PERSISTENCE_ENABLED": True,
        }
    )

    close_persistence(app)

    connection.close.assert_called_once()

    assert "mongodb_connection" not in app.extensions
    assert app.config["AUDIT_REPOSITORY"] is None


def test_close_persistence_is_idempotent(monkeypatch):
    from unittest.mock import MagicMock

    from backend import close_persistence

    connection = MagicMock()

    monkeypatch.setattr(
        "backend.MongoDBConnection",
        lambda: connection,
    )

    app = create_app(
        {
            "TESTING": True,
            "PERSISTENCE_ENABLED": True,
        }
    )

    close_persistence(app)
    close_persistence(app)

    connection.close.assert_called_once()


def test_close_persistence_preserves_injected_repository():
    from backend import close_persistence

    repository = InMemoryAuditRepository()

    app = create_app(
        {
            "TESTING": True,
            "AUDIT_REPOSITORY": repository,
        }
    )

    close_persistence(app)

    assert app.config["AUDIT_REPOSITORY"] is repository
