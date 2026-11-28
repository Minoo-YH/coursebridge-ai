from typing import Any

from pymongo.collection import Collection
from pymongo.errors import DuplicateKeyError

from backend.schemas.persistence import AuditRecord


class MongoDBAuditRepository:
    """MongoDB implementation of the audit repository."""

    def __init__(
        self,
        collection: Collection[dict[str, Any]],
    ) -> None:
        self._collection = collection

    def save(self, record: AuditRecord) -> AuditRecord:
        document = record.model_dump(mode="python")
        document["_id"] = document.pop("audit_id")

        try:
            self._collection.insert_one(document)
        except DuplicateKeyError as exc:
            raise ValueError(
                "Audit ID already exists"
            ) from exc

        return self._to_record(document)

    def get_by_id(self, audit_id: str) -> AuditRecord | None:
        document = self._collection.find_one(
            {"_id": audit_id}
        )

        if document is None:
            return None

        return self._to_record(document)

    def list_recent(self, limit: int = 20) -> list[AuditRecord]:
        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100")

        documents = (
            self._collection.find()
            .sort([("created_at", -1), ("_id", -1)])
            .limit(limit)
        )

        return [
            self._to_record(document)
            for document in documents
        ]

    @staticmethod
    def _to_record(document: dict[str, Any]) -> AuditRecord:
        data = document.copy()
        data["audit_id"] = data.pop("_id")

        return AuditRecord.model_validate(data)
        