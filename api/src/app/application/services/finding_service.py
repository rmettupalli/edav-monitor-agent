from __future__ import annotations

from datetime import UTC, datetime

from app.application.contracts import MonitoringRepository
from app.config.settings import Settings
from app.domain.enums import FindingStatus
from app.domain.models import Finding, FindingAcknowledgement, FindingEvent, FindingExceptionState, FindingSuppressionState
from app.shared.exceptions import NotFoundError


class FindingService:
    def __init__(self, repository: MonitoringRepository, settings: Settings) -> None:
        self._repository = repository
        self._settings = settings

    async def list_findings(
        self,
        tenant_id: str,
        *,
        status: list[str] | None = None,
        severity: list[str] | None = None,
        check_code: str | None = None,
        subscription_id: str | None = None,
        resource_group_name: str | None = None,
    ) -> list[Finding]:
        return await self._repository.list_findings(
            tenant_id,
            status=status,
            severity=severity,
            check_code=check_code,
            subscription_id=subscription_id,
            resource_group_name=resource_group_name,
        )

    async def get_finding(self, tenant_id: str, finding_id: str) -> Finding:
        finding = await self._repository.get_finding(tenant_id, finding_id)
        if finding is None:
            raise NotFoundError(f"Finding '{finding_id}' was not found")
        return finding

    async def acknowledge_finding(
        self,
        tenant_id: str,
        finding_id: str,
        *,
        acknowledged_by: str,
        note: str | None = None,
        acknowledged_at: datetime | None = None,
    ) -> Finding:
        finding = await self.get_finding(tenant_id, finding_id)
        finding.status = FindingStatus.OPEN
        finding.acknowledgement = FindingAcknowledgement(
            is_acknowledged=True,
            acknowledged_by=acknowledged_by,
            acknowledged_at=acknowledged_at or datetime.now(UTC),
            note=note,
        )
        finding.updated_at = datetime.now(UTC)
        return await self._repository.upsert_finding(finding)

    async def resolve_finding(self, tenant_id: str, finding_id: str) -> Finding:
        finding = await self.get_finding(tenant_id, finding_id)
        finding.mark_closed("manual")
        return await self._repository.upsert_finding(finding)

    async def list_events(self, tenant_id: str, finding_key: str | None = None) -> list[FindingEvent]:
        return await self._repository.list_events(tenant_id, finding_key)

    async def list_suppressions(self, tenant_id: str, active_only: bool = False):
        return await self._repository.list_suppressions(tenant_id, active_only=active_only)

    async def upsert_suppression_state(self, tenant_id: str, finding_id: str, rule_id: str | None) -> Finding:
        finding = await self.get_finding(tenant_id, finding_id)
        finding.suppression = FindingSuppressionState(is_suppressed=bool(rule_id), rule_id=rule_id)
        if rule_id:
            finding.exception = FindingExceptionState()
            finding.status = FindingStatus.EXEMPTED
        elif finding.status == FindingStatus.EXEMPTED:
            finding.status = FindingStatus.OPEN
        finding.updated_at = datetime.now(UTC)
        return await self._repository.upsert_finding(finding)
