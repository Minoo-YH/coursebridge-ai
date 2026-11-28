from backend.repositories.base import AuditRepository
from backend.schemas.persistence import AuditRecord


class AuditHistoryService:
    """Provide read access to previous curriculum audits."""

    def __init__(self, repository: AuditRepository) -> None:
        self._repository = repository

    def list_recent(
        self,
        limit: int = 20,
    ) -> list[AuditRecord]:
        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100")

        return self._repository.list_recent(limit)

    def get_by_id(
        self,
        audit_id: str,
    ) -> AuditRecord | None:
        return self._repository.get_by_id(audit_id)
