from typing import Protocol

from backend.schemas.persistence import AuditRecord


class AuditRepository(Protocol):
    """Define the persistence contract for curriculum audits."""

    def save(self, record: AuditRecord) -> AuditRecord:
        """Persist a new audit record."""
        ...

    def get_by_id(self, audit_id: str) -> AuditRecord | None:
        """Retrieve an audit by its unique identifier."""
        ...

    def list_recent(self, limit: int = 20) -> list[AuditRecord]:
        """Retrieve recent audits, newest first."""
        ...
        