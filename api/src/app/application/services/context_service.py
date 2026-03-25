from __future__ import annotations

from app.application.contracts import MonitoringRepository
from app.config.settings import Settings
from app.infrastructure.azure.resource_manager_client import AzureResourceManagerClient, NullResourceManagerClient
from app.domain.models import (
    CheckDefinition,
    ResourceGroupScope,
    SubscriptionScope,
    SuppressionRule,
    utc_now,
)


class ContextService:
    def __init__(
        self,
        repository: MonitoringRepository,
        settings: Settings,
        resource_manager_client: AzureResourceManagerClient | NullResourceManagerClient | None = None,
    ) -> None:
        self._repository = repository
        self._settings = settings
        self._resource_manager_client = resource_manager_client or NullResourceManagerClient()

    async def list_subscriptions(self, tenant_id: str) -> list[SubscriptionScope]:
        return await self._repository.list_subscriptions(tenant_id)

    async def upsert_subscription(self, subscription: SubscriptionScope) -> SubscriptionScope:
        subscription.tenant_id = subscription.tenant_id or self._settings.default_tenant_id
        subscription.updated_at = utc_now()
        return await self._repository.upsert_subscription(subscription)

    async def list_resource_groups(self, tenant_id: str, subscription_id: str | None = None) -> list[ResourceGroupScope]:
        return await self._repository.list_resource_groups(tenant_id, subscription_id)

    async def discover_resource_groups(self, subscription_id: str) -> list[dict]:
        return await self._resource_manager_client.list_resource_groups(subscription_id)

    async def upsert_resource_group(self, resource_group: ResourceGroupScope) -> ResourceGroupScope:
        resource_group.tenant_id = resource_group.tenant_id or self._settings.default_tenant_id
        resource_group.updated_at = utc_now()
        return await self._repository.upsert_resource_group(resource_group)

    async def list_checks(self, tenant_id: str) -> list[CheckDefinition]:
        return await self._repository.list_checks(tenant_id)

    async def upsert_check(self, check: CheckDefinition) -> CheckDefinition:
        check.tenant_id = check.tenant_id or self._settings.default_tenant_id
        check.updated_at = utc_now()
        return await self._repository.upsert_check(check)

    async def list_suppressions(self, tenant_id: str, active_only: bool = False) -> list[SuppressionRule]:
        return await self._repository.list_suppressions(tenant_id, active_only=active_only)

    async def upsert_suppression(self, suppression: SuppressionRule) -> SuppressionRule:
        suppression.tenant_id = suppression.tenant_id or self._settings.default_tenant_id
        suppression.updated_at = utc_now()
        return await self._repository.upsert_suppression(suppression)
