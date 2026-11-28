import os
from typing import Any

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.database import Database


class MongoDBConnection:
    """Manage MongoDB client and database access."""

    def __init__(self) -> None:
        load_dotenv()

        uri = os.getenv("MONGODB_URI")
        database_name = os.getenv("MONGODB_DATABASE")

        if not uri or not database_name:
            raise ValueError("MongoDB configuration is missing")

        self._client: MongoClient[dict[str, Any]] = MongoClient(
            uri,
            serverSelectionTimeoutMS=5000,
            tz_aware=True,
        )

        self._database = self._client[database_name]

    def get_database(self) -> Database[dict[str, Any]]:
        return self._database

    def ping(self) -> bool:
        response = self._client.admin.command("ping")
        return response.get("ok") == 1.0

    def close(self) -> None:
        self._client.close()
        