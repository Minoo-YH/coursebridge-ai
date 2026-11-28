from backend.schemas.persistence import AuditRecord


class InMemoryAuditRepository:
    """In-memory implementation of the audit repository."""

    def __init__(self) -> None:
        self._records: dict[str, AuditRecord] = {}

    def save(self, record: AuditRecord) -> AuditRecord:
        if record.audit_id in self._records:
            raise ValueError("Audit ID already exists")

        self._records[record.audit_id] = record.model_copy(
            deep=True
        )

        return record.model_copy(deep=True)

    def get_by_id(self, audit_id: str) -> AuditRecord | None:
        record = self._records.get(audit_id)

        if record is None:
            return None

        return record.model_copy(deep=True)

    def list_recent(self, limit: int = 20) -> list[AuditRecord]:
        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100")

        records = sorted(
            self._records.values(),
            key=lambda record: (
                record.created_at,
                record.audit_id,
            ),
            reverse=True,
        )

        return [
            record.model_copy(deep=True)
            for record in records[:limit]
        ]
        