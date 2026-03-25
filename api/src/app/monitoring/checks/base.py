from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha1
from typing import Protocol

from app.domain.models import CheckDefinition, Finding, ResourceGroupScope, SubscriptionScope, SuppressionRule
from app.infrastructure.azure.monitor_client import AzureMonitorQueryClient, NullMonitorQueryClient
from app.infrastructure.azure.resource_graph_client import AzureResourceGraphQueryClient, NullResourceGraphQueryClient
from app.infrastructure.azure.resource_manager_client import AzureResourceManagerClient, NullResourceManagerClient


@dataclass(slots=True)
class CheckContext:
    tenant_id: str
    run_id: str
    subscriptions: list[SubscriptionScope]
    resource_groups: list[ResourceGroupScope]
    check_definition: CheckDefinition
    suppressions: list[SuppressionRule]
    resource_graph_client: AzureResourceGraphQueryClient | NullResourceGraphQueryClient
    resource_manager_client: AzureResourceManagerClient | NullResourceManagerClient
    monitor_client: AzureMonitorQueryClient | NullMonitorQueryClient


class MonitoringCheck(Protocol):
    code: str
    description: str

    async def execute(self, context: CheckContext) -> list[Finding]: ...


def make_finding_key(tenant_id: str, check_code: str, resource_id: str, discriminator: str) -> str:
    return sha1(f"{tenant_id}|{check_code}|{resource_id}|{discriminator}".encode("utf-8")).hexdigest()
