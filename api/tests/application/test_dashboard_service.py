from __future__ import annotations

import asyncio

from app.application.repositories import InMemoryMonitoringRepository
from app.application.services.dashboard_service import DashboardService
from app.config.settings import Settings
from app.domain.models import ResourceGroupScope, SubscriptionScope


class StubResourceGraphClient:
    def __init__(self) -> None:
        self.queries: list[str] = []

    async def query(self, resource_query) -> list[dict]:
        self.queries.append(resource_query.query)
        if "summarize totalResources = count() by subscriptionId" in resource_query.query:
            return [{"subscriptionId": "sub-1", "totalResources": 12}]
        if "summarize totalResources = count() by categoryKey" in resource_query.query:
            return [
                {"categoryKey": "network", "totalResources": 5},
                {"categoryKey": "storage_accounts", "totalResources": 2},
            ]
        return []


def test_dashboard_summary_uses_seeded_scope() -> None:
    settings = Settings(use_in_memory_repository=True)
    repository = InMemoryMonitoringRepository(settings.default_tenant_id)
    service = DashboardService(repository, settings)
    summary = asyncio.run(service.build_summary(settings.default_tenant_id))
    assert summary.total_subscriptions == 1
    assert summary.total_resource_groups == 1


def test_inventory_summary_uses_monitored_scope_and_fixed_categories() -> None:
    settings = Settings(use_in_memory_repository=True)
    repository = InMemoryMonitoringRepository(settings.default_tenant_id)
    repository._subscriptions[settings.default_tenant_id] = {
        "sub-1": SubscriptionScope(
            id="sub:1",
            tenant_id=settings.default_tenant_id,
            subscription_id="sub-1",
            display_name="Scope A",
            resource_group_mode="allow_list",
        )
    }
    repository._resource_groups[settings.default_tenant_id] = {
        "/subscriptions/sub-1/resourceGroups/rg-alpha": ResourceGroupScope(
            id="rg:1",
            tenant_id=settings.default_tenant_id,
            subscription_id="sub-1",
            resource_group_name="rg-alpha",
            resource_group_id="/subscriptions/sub-1/resourceGroups/rg-alpha",
        )
    }
    resource_graph = StubResourceGraphClient()
    service = DashboardService(repository, settings, resource_graph)

    summary = asyncio.run(service.build_inventory_summary(settings.default_tenant_id))

    assert summary.total_resources == 12
    assert summary.total_subscriptions == 1
    assert summary.total_resource_groups == 1
    assert summary.subscriptions[0].subscription_name == "Scope A"
    assert summary.subscriptions[0].total_resources == 12
    type_counts = {item.category_key: item.total_resources for item in summary.resource_types}
    assert type_counts["network"] == 5
    assert type_counts["storage_accounts"] == 2
    assert type_counts["data_factory"] == 0
    assert any("resourceGroup in~ ('rg-alpha')" in query for query in resource_graph.queries)
