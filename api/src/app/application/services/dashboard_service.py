from __future__ import annotations

from datetime import UTC, datetime, timedelta

from app.application.contracts import MonitoringRepository
from app.config.settings import Settings
from app.domain.enums import FindingStatus, Severity
from app.domain.models import (
    DashboardSummary,
    DashboardTrendPoint,
    InventoryResourceTypeCount,
    InventorySubscriptionCount,
    InventorySummary,
)
from app.infrastructure.azure.resource_graph_client import AzureResourceGraphQueryClient, NullResourceGraphQueryClient, ResourceGraphQuery


class DashboardService:
    RESOURCE_CATEGORY_DEFINITIONS: list[tuple[str, str, str]] = [
        ("storage_accounts", "Storage Accounts", "type =~ 'microsoft.storage/storageaccounts'"),
        ("data_factory", "Data Factory", "type =~ 'microsoft.datafactory/factories'"),
        ("web_apps", "Web Apps", "type =~ 'microsoft.web/sites' and (isempty(kind) or kind !contains 'functionapp')"),
        ("function_apps", "Function Apps", "type =~ 'microsoft.web/sites' and kind contains 'functionapp'"),
        ("container_apps", "Container Apps", "type =~ 'microsoft.app/containerapps'"),
        ("key_vaults", "Key Vaults", "type =~ 'microsoft.keyvault/vaults'"),
        ("sql_databases", "SQL Databases", "type =~ 'microsoft.sql/servers/databases'"),
        ("virtual_machines", "VMs", "type =~ 'microsoft.compute/virtualmachines'"),
        (
            "ai_services",
            "AI Services",
            "type startswith 'microsoft.cognitiveservices/' or type startswith 'microsoft.machinelearningservices/'",
        ),
        ("network", "Network", "type startswith 'microsoft.network/'"),
    ]

    def __init__(
        self,
        repository: MonitoringRepository,
        settings: Settings,
        resource_graph_client: AzureResourceGraphQueryClient | NullResourceGraphQueryClient | None = None,
    ) -> None:
        self._repository = repository
        self._settings = settings
        self._resource_graph_client = resource_graph_client or NullResourceGraphQueryClient()

    async def build_summary(self, tenant_id: str) -> DashboardSummary:
        subscriptions = await self._repository.list_subscriptions(tenant_id)
        resource_groups = await self._repository.list_resource_groups(tenant_id)
        findings = await self._repository.list_findings(
            tenant_id,
            status=[FindingStatus.OPEN, FindingStatus.EXEMPTED, FindingStatus.OUT_OF_SCOPE, FindingStatus.CLOSED],
        )
        runs = await self._repository.list_runs(tenant_id)
        latest_run = self._select_summary_run(runs)
        return DashboardSummary(
            tenant_id=tenant_id,
            total_subscriptions=len(subscriptions),
            total_resource_groups=len(resource_groups),
            open_findings=sum(1 for item in findings if item.status == FindingStatus.OPEN),
            exempted_findings=sum(1 for item in findings if item.status == FindingStatus.EXEMPTED),
            out_of_scope_findings=sum(1 for item in findings if item.status == FindingStatus.OUT_OF_SCOPE),
            closed_findings=sum(1 for item in findings if item.status == FindingStatus.CLOSED),
            critical_findings=sum(1 for item in findings if item.severity == Severity.CRITICAL),
            high_findings=sum(1 for item in findings if item.severity == Severity.HIGH),
            last_run=latest_run,
            next_run_at=self._calculate_next_run(),
        )

    async def build_trends(self, tenant_id: str, days: int) -> list[DashboardTrendPoint]:
        runs = await self._repository.list_runs(tenant_id)
        start_date = (datetime.now(UTC) - timedelta(days=days - 1)).date()
        points: dict[datetime, DashboardTrendPoint] = {}
        for offset in range(days):
            bucket = datetime.combine(start_date + timedelta(days=offset), datetime.min.time(), tzinfo=UTC)
            points[bucket] = DashboardTrendPoint(date=bucket)

        for run in runs:
            if run.completed_at is None or not self._is_completed_run(run):
                continue
            bucket = datetime.combine(run.completed_at.date(), datetime.min.time(), tzinfo=UTC)
            point = points.get(bucket)
            if point is None:
                continue
            point.open_findings += run.finding_counts.open
            point.new_findings += run.finding_counts.new
            point.closed_findings += run.finding_counts.closed
            point.critical_findings += run.finding_counts.critical

        return list(points.values())

    async def build_inventory_summary(self, tenant_id: str) -> InventorySummary:
        snapshot = await self._repository.get_inventory_snapshot(tenant_id)
        if snapshot is not None:
            return snapshot.summary

        return await self._build_inventory_summary_live(tenant_id)

    async def _build_inventory_summary_live(self, tenant_id: str) -> InventorySummary:
        subscriptions = [item for item in await self._repository.list_subscriptions(tenant_id) if item.enabled]
        resource_groups = [item for item in await self._repository.list_resource_groups(tenant_id) if item.enabled]
        if not subscriptions:
            return InventorySummary(tenant_id=tenant_id)

        scope_predicate = self._build_scope_predicate(subscriptions, resource_groups)
        if scope_predicate is None:
            return InventorySummary(
                tenant_id=tenant_id,
                total_subscriptions=len(subscriptions),
                total_resource_groups=len(resource_groups),
            )

        try:
            subscription_rows = await self._resource_graph_client.query(
                ResourceGraphQuery(
                    subscriptions=[item.subscription_id for item in subscriptions],
                    query=self._subscription_inventory_query(scope_predicate),
                )
            )
            type_rows = await self._resource_graph_client.query(
                ResourceGraphQuery(
                    subscriptions=[item.subscription_id for item in subscriptions],
                    query=self._resource_type_inventory_query(scope_predicate),
                )
            )
        except Exception:
            return InventorySummary(
                tenant_id=tenant_id,
                total_subscriptions=len(subscriptions),
                total_resource_groups=len(resource_groups),
                subscriptions=[
                    InventorySubscriptionCount(
                        subscription_id=item.subscription_id,
                        subscription_name=item.display_name,
                        total_resources=0,
                    )
                    for item in sorted(subscriptions, key=lambda sub: sub.display_name.lower())
                ],
                resource_types=[
                    InventoryResourceTypeCount(category_key=key, label=label, total_resources=0)
                    for key, label, _ in self.RESOURCE_CATEGORY_DEFINITIONS
                ],
                error_message="Inventory counts are temporarily unavailable because the Azure Resource Graph query failed.",
            )

        subscription_name_map = {item.subscription_id.lower(): item.display_name for item in subscriptions}
        subscription_counts = [
            InventorySubscriptionCount(
                subscription_id=str(row.get("subscriptionId") or ""),
                subscription_name=subscription_name_map.get(str(row.get("subscriptionId") or "").lower(), "Unknown subscription"),
                total_resources=int(row.get("totalResources") or 0),
            )
            for row in subscription_rows
            if row.get("subscriptionId")
        ]
        subscription_counts.sort(key=lambda item: (-item.total_resources, item.subscription_name.lower()))

        type_row_map = {str(row.get("categoryKey") or ""): int(row.get("totalResources") or 0) for row in type_rows}
        resource_types = [
            InventoryResourceTypeCount(category_key=key, label=label, total_resources=type_row_map.get(key, 0))
            for key, label, _ in self.RESOURCE_CATEGORY_DEFINITIONS
        ]
        resource_types.sort(key=lambda item: (-item.total_resources, item.label.lower()))

        return InventorySummary(
            tenant_id=tenant_id,
            total_resources=sum(item.total_resources for item in subscription_counts),
            total_subscriptions=len(subscriptions),
            total_resource_groups=len(resource_groups),
            subscriptions=subscription_counts,
            resource_types=resource_types,
        )

    def _calculate_next_run(self) -> datetime:
        now = datetime.now(UTC)
        next_run = now.replace(
            hour=self._settings.daily_scan_hour,
            minute=self._settings.daily_scan_minute,
            second=0,
            microsecond=0,
        )
        if next_run <= now:
            next_run += timedelta(days=1)
        return next_run

    def _select_summary_run(self, runs):
        if not runs:
            return None
        for run in runs:
            if self._is_informative_run(run):
                return run
        return runs[0]

    @staticmethod
    def _is_completed_run(run) -> bool:
        return run.status.value in {"completed", "partial"}

    @classmethod
    def _is_informative_run(cls, run) -> bool:
        return cls._is_completed_run(run) and any(result.status.value == "completed" for result in run.check_results)

    def _build_scope_predicate(self, subscriptions, resource_groups) -> str | None:
        group_map: dict[str, list[str]] = {}
        for item in resource_groups:
            group_map.setdefault(item.subscription_id.lower(), []).append(item.resource_group_name)

        clauses: list[str] = []
        for subscription in subscriptions:
            subscription_id = subscription.subscription_id
            if subscription.resource_group_mode == "all":
                clauses.append(f"(subscriptionId =~ '{self._escape_literal(subscription_id)}')")
                continue

            group_names = group_map.get(subscription_id.lower(), [])
            if not group_names:
                continue
            group_list = ", ".join(f"'{self._escape_literal(name)}'" for name in sorted(set(group_names), key=str.lower))
            clauses.append(
                f"(subscriptionId =~ '{self._escape_literal(subscription_id)}' and resourceGroup in~ ({group_list}))"
            )

        if not clauses:
            return None
        return " or ".join(clauses)

    @staticmethod
    def _escape_literal(value: str) -> str:
        return value.replace("\\", "\\\\").replace("'", "\\'")

    def _subscription_inventory_query(self, scope_predicate: str) -> str:
        return f"""
Resources
| where {scope_predicate}
| summarize totalResources = count() by subscriptionId
| order by totalResources desc
        """.strip()

    def _resource_type_inventory_query(self, scope_predicate: str) -> str:
        cases = ",\n    ".join(
            f"{predicate}, '{self._escape_literal(key)}'" for key, _, predicate in self.RESOURCE_CATEGORY_DEFINITIONS
        )
        return f"""
Resources
| where {scope_predicate}
| extend categoryKey = case(
    {cases},
    'other')
| where categoryKey != 'other'
| summarize totalResources = count() by categoryKey
| order by totalResources desc
        """.strip()
