from __future__ import annotations

import asyncio

from app.application.repositories import InMemoryMonitoringRepository
from app.config.settings import Settings
from app.infrastructure.azure.monitor_client import NullMonitorQueryClient
from app.infrastructure.azure.resource_graph_client import NullResourceGraphQueryClient, ResourceGraphQuery
from app.infrastructure.azure.resource_manager_client import NullResourceManagerClient
from app.monitoring.orchestrator import DefaultMonitoringOrchestrator


class StubGraphClient(NullResourceGraphQueryClient):
    async def query(self, resource_query: ResourceGraphQuery):
        if "privateendpoints" in resource_query.query:
            return [
                {
                    "id": "/subscriptions/sub1/resourceGroups/rg1/providers/Microsoft.Network/privateEndpoints/pe1",
                    "name": "pe1",
                    "subscriptionId": "sub1",
                    "resourceGroup": "rg1",
                    "resourceType": "Microsoft.Network/privateEndpoints",
                    "connectionState": "Disconnected",
                    "privateLinkServiceId": "/subscriptions/sub1/providers/Microsoft.Sql/servers/sql1",
                }
            ]
        return []


def test_orchestrator_emits_findings_and_events() -> None:
    settings = Settings(use_in_memory_repository=True)
    repository = InMemoryMonitoringRepository(settings.default_tenant_id)
    orchestrator = DefaultMonitoringOrchestrator(
        repository=repository,
        resource_graph_client=StubGraphClient(),
        resource_manager_client=NullResourceManagerClient(),
        monitor_client=NullMonitorQueryClient(),
        settings=settings,
    )
    result = asyncio.run(
        orchestrator.execute(
            tenant_id=settings.default_tenant_id,
            triggered_by="tester",
            trigger_type="manual",
        )
    )
    assert result.run.status in {"completed", "partial"}
    assert len(result.findings) >= 1
    assert len(result.events) >= 1
