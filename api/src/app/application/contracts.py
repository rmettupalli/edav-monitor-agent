from __future__ import annotations

from collections.abc import Iterable
from typing import Protocol

from app.domain.models import (
    CheckDefinition,
    CheckProfile,
    DashboardTrendPoint,
    DashboardSummary,
    Finding,
    FindingEvent,
    InventorySnapshot,
    MonitorRun,
    ResourceGroupScope,
    RunExecutionResult,
    SubscriptionScope,
    SuppressionRule,
)


class MonitoringRepository(Protocol):
    async def list_subscriptions(self, tenant_id: str) -> list[SubscriptionScope]: ...

    async def get_subscription(self, tenant_id: str, subscription_id: str) -> SubscriptionScope | None: ...

    async def upsert_subscription(self, subscription: SubscriptionScope) -> SubscriptionScope: ...

    async def list_resource_groups(
        self,
        tenant_id: str,
        subscription_id: str | None = None,
    ) -> list[ResourceGroupScope]: ...

    async def get_resource_group(
        self,
        tenant_id: str,
        resource_group_id: str,
    ) -> ResourceGroupScope | None: ...

    async def upsert_resource_group(self, resource_group: ResourceGroupScope) -> ResourceGroupScope: ...

    async def list_checks(self, tenant_id: str) -> list[CheckDefinition]: ...

    async def get_check(self, tenant_id: str, check_code: str) -> CheckDefinition | None: ...

    async def upsert_check(self, check: CheckDefinition) -> CheckDefinition: ...

    async def list_profiles(self, tenant_id: str) -> list[CheckProfile]: ...

    async def get_profile(self, tenant_id: str, profile_id: str) -> CheckProfile | None: ...

    async def upsert_profile(self, profile: CheckProfile) -> CheckProfile: ...

    async def list_suppressions(self, tenant_id: str, active_only: bool = False) -> list[SuppressionRule]: ...

    async def get_suppression(self, tenant_id: str, suppression_id: str) -> SuppressionRule | None: ...

    async def upsert_suppression(self, suppression: SuppressionRule) -> SuppressionRule: ...

    async def list_findings(
        self,
        tenant_id: str,
        *,
        status: Iterable[str] | None = None,
        severity: Iterable[str] | None = None,
        check_code: str | None = None,
        subscription_id: str | None = None,
        resource_group_name: str | None = None,
    ) -> list[Finding]: ...

    async def get_finding(self, tenant_id: str, finding_id: str) -> Finding | None: ...

    async def upsert_finding(self, finding: Finding) -> Finding: ...

    async def list_events(self, tenant_id: str, finding_key: str | None = None) -> list[FindingEvent]: ...

    async def append_event(self, event: FindingEvent) -> FindingEvent: ...

    async def list_runs(self, tenant_id: str) -> list[MonitorRun]: ...

    async def get_run(self, tenant_id: str, run_id: str) -> MonitorRun | None: ...

    async def upsert_run(self, run: MonitorRun) -> MonitorRun: ...

    async def delete_run_lock(self, tenant_id: str) -> None: ...

    async def acquire_run_lock(self, tenant_id: str, run_id: str) -> bool: ...

    async def release_run_lock(self, tenant_id: str, run_id: str) -> None: ...

    async def get_inventory_snapshot(self, tenant_id: str) -> InventorySnapshot | None: ...

    async def upsert_inventory_snapshot(self, snapshot: InventorySnapshot) -> None: ...


class MonitoringOrchestrator(Protocol):
    async def execute(
        self,
        *,
        tenant_id: str,
        triggered_by: str | None,
        trigger_type: str,
    ) -> RunExecutionResult: ...


class SummaryProvider(Protocol):
    async def build_summary(self, tenant_id: str) -> DashboardSummary: ...

    async def build_trends(self, tenant_id: str, days: int) -> list[DashboardTrendPoint]: ...

