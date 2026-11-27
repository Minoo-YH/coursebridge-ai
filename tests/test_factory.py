
from backend import create_app


def test_factory_creates_independent_apps():
    first = create_app({"TESTING": True})
    second = create_app({"TESTING": False})

    assert first is not second
    assert first.testing is True
    assert second.testing is False


def test_factory_registers_blueprint():
    app = create_app({"TESTING": True})

    assert "api" in app.blueprints


def test_factory_configures_request_limit():
    app = create_app()

    assert app.config["MAX_CONTENT_LENGTH"] == 128 * 1024


def test_factory_serves_homepage():
    app = create_app({"TESTING": True})

    response = app.test_client().get("/")

    assert response.status_code == 200
