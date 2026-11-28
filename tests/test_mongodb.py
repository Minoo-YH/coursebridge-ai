from unittest.mock import patch

import pytest

from backend.database.mongodb import MongoDBConnection


@pytest.fixture
def mongo_client(monkeypatch):
    monkeypatch.setenv(
        "MONGODB_URI",
        "mongodb://127.0.0.1:27017",
    )
    monkeypatch.setenv(
        "MONGODB_DATABASE",
        "coursebridge_test",
    )

    with (
        patch("backend.database.mongodb.load_dotenv"),
        patch("backend.database.mongodb.MongoClient") as client,
    ):
        yield client


def test_connection_initialization(mongo_client):
    MongoDBConnection()

    mongo_client.assert_called_once_with(
        "mongodb://127.0.0.1:27017",
        serverSelectionTimeoutMS=5000,
        tz_aware=True,
    )


def test_get_database(mongo_client):
    connection = MongoDBConnection()

    database = connection.get_database()

    mongo_client.return_value.__getitem__.assert_called_once_with(
        "coursebridge_test"
    )

    assert database is mongo_client.return_value.__getitem__.return_value


def test_successful_ping(mongo_client):
    mongo_client.return_value.admin.command.return_value = {
        "ok": 1.0
    }

    connection = MongoDBConnection()

    assert connection.ping() is True


def test_unsuccessful_ping(mongo_client):
    mongo_client.return_value.admin.command.return_value = {
        "ok": 0.0
    }

    connection = MongoDBConnection()

    assert connection.ping() is False


def test_close_connection(mongo_client):
    connection = MongoDBConnection()

    connection.close()

    mongo_client.return_value.close.assert_called_once()


@pytest.mark.parametrize(
    "variable",
    ["MONGODB_URI", "MONGODB_DATABASE"],
)
def test_missing_configuration(
    mongo_client,
    monkeypatch,
    variable,
):
    monkeypatch.delenv(variable, raising=False)

    with pytest.raises(
        ValueError,
        match="MongoDB configuration is missing",
    ):
        MongoDBConnection()

    mongo_client.assert_not_called()
    