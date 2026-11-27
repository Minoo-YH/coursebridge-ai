from backend.schemas.audit import CourseSources
from backend.schemas.finding import AuditFinding, AuditResponse


class EvidenceService:
    """Verify AI findings against original course documents."""

    def verify(
        self,
        response: AuditResponse,
        sources: CourseSources,
    ) -> AuditResponse:
        documents = sources.model_dump()
        verified: list[AuditFinding] = []

        for finding in response.findings:
            document = documents[finding.source]

            if finding.quote.strip() and finding.quote in document:
                verified.append(finding)

        return AuditResponse(findings=verified)
