from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from app.application.contracts import MonitoringRepository
from app.application.repositories import InMemoryMonitoringRepository
from app.config.settings import Settings
from app.domain.models import CheckDefinition, CheckProfile, Finding, FindingEvent, InventorySnapshot, MonitorRun, ResourceGroupScope, SubscriptionScope, SuppressionRule

try:  # pragma: no cover - optional dependency
    from azure.cosmos.aio import CosmosClient
    from azure.cosmos.exceptions import CosmosHttpResponseError, CosmosResourceNotFoundError
    from azure.cosmos.partition_key import _Undefined
except ImportError:  # pragma: no cover
    CosmosClient = None  # type: ignore[assignment]
    CosmosHttpResponseError = Exception  # type: ignore[assignment]
    CosmosResourceNotFoundError = Exception  # type: ignore[assignment]
    _Undefined = None  # type: ignore[assignment]


class CosmosMonitoringRepository(MonitoringRepository):
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._fallback = InMemoryMonitoringRepository(settings.default_tenant_id)
        self._client = None
        self._database = None
        if CosmosClient is not None and settings.cosmos_account_uri:
            self._client = CosmosClient(url=settings.cosmos_account_uri, credential=settings.cosmos_key or None)

    async def _get_database(self):
        if self._client is None:
            return None
        if self._database is None:
            self._database = self._client.get_database_client(self._settings.cosmos_database_name)
        return self._database

    async def _container(self, name: str):
        database = await self._get_database()
        if database is None:
            return None
        return database.get_container_client(name)

    async def _query(self, container_name: str, query: str, parameters: list[dict[str, Any]]) -> list[dict[str, Any]]:
        container = await self._container(container_name)
        if container is None:
            return []
        items = container.query_items(query=query, parameters=parameters)
        return [item async for item in items]

    async def _upsert(self, container_name: str, item: dict[str, Any]) -> None:
        container = await self._container(container_name)
        if container is None:
            return
        await container.upsert_item(self._with_partition_fields(container_name, item))

    async def _delete(self, container_name: str, item_id: str, partition_key: str) -> None:
        container = await self._container(container_name)
        if container is None:
            return
        try:
            await container.delete_item(item=item_id, partition_key=partition_key)
        except CosmosResourceNotFoundError:
            return

    def _with_partition_fields(self, container_name: str, item: dict[str, Any]) -> dict[str, Any]:
        payload = dict(item)
        if payload.get("ttl") is None:
            payload.pop("ttl", None)
        if container_name == self._settings.cosmos_config_container:
            payload.setdefault("TenantId", payload.get("tenantId") or payload.get("tenant_id"))
        elif container_name in {
            self._settings.cosmos_runs_container,
            self._settings.cosmos_findings_container,
            self._settings.cosmos_events_container,
        }:
            payload.setdefault("SubscriptionId", payload.get("subscriptionId") or payload.get("subscription_id") or payload.get("tenantId") or payload.get("tenant_id"))
        return payload

    async def list_subscriptions(self, tenant_id: str) -> list[SubscriptionScope]:
        items = await self._query(
            self._settings.cosmos_config_container,
            "SELECT * FROM c WHERE (c.tenantId = @tenant OR c.tenant_id = @tenant) AND (c.docType = 'subscription_target' OR c.doc_type = 'subscription_target')",
            [{"name": "@tenant", "value": tenant_id}],
        )
        if not items:
            return await self._fallback.list_subscriptions(tenant_id)
        return [SubscriptionScope.model_validate(item) for item in items]

    async def get_subscription(self, tenant_id: str, subscription_id: str) -> SubscriptionScope | None:
        subscriptions = await self.list_subscriptions(tenant_id)
        return next((item for item in subscriptions if item.subscription_id == subscription_id), None)

    async def upsert_subscription(self, subscription: SubscriptionScope) -> SubscriptionScope:
        if self._client is None:
            return await self._fallback.upsert_subscription(subscription)
        await self._upsert(self._settings.cosmos_config_container, subscription.model_dump(mode="json", by_alias=True))
        return subscription

    async def list_resource_groups(self, tenant_id: str, subscription_id: str | None = None) -> list[ResourceGroupScope]:
        query = "SELECT * FROM c WHERE (c.tenantId = @tenant OR c.tenant_id = @tenant) AND (c.docType = 'resource_group_target' OR c.doc_type = 'resource_group_target')"
        parameters = [{"name": "@tenant", "value": tenant_id}]
        if subscription_id:
            query += " AND (c.subscriptionId = @subscription OR c.subscription_id = @subscription)"
            parameters.append({"name": "@subscription", "value": subscription_id})
        items = await self._query(self._settings.cosmos_config_container, query, parameters)
        if not items:
            return await self._fallback.list_resource_groups(tenant_id, subscription_id)
        return [ResourceGroupScope.model_validate(item) for item in items]

    async def get_resource_group(self, tenant_id: str, resource_group_id: str) -> ResourceGroupScope | None:
        groups = await self.list_resource_groups(tenant_id)
        return next((item for item in groups if item.resource_group_id == resource_group_id), None)

    async def upsert_resource_group(self, resource_group: ResourceGroupScope) -> ResourceGroupScope:
        if self._client is None:
            return await self._fallback.upsert_resource_group(resource_group)
        await self._upsert(self._settings.cosmos_config_container, resource_group.model_dump(mode="json", by_alias=True))
        return resource_group

    async def list_checks(self, tenant_id: str) -> list[CheckDefinition]:
        items = await self._query(
            self._settings.cosmos_config_container,
            "SELECT * FROM c WHERE (c.tenantId = @tenant OR c.tenant_id = @tenant) AND (c.docType = 'check_definition' OR c.doc_type = 'check_definition')",
            [{"name": "@tenant", "value": tenant_id}],
        )
        if not items:
            return await self._fallback.list_checks(tenant_id)
        return [CheckDefinition.model_validate(item) for item in items]

    async def get_check(self, tenant_id: str, check_code: str) -> CheckDefinition | None:
        checks = await self.list_checks(tenant_id)
        return next((item for item in checks if item.check_code == check_code), None)

    async def upsert_check(self, check: CheckDefinition) -> CheckDefinition:
        if self._client is None:
            return await self._fallback.upsert_check(check)
        await self._upsert(self._settings.cosmos_config_container, check.model_dump(mode="json", by_alias=True))
        return check

    async def list_profiles(self, tenant_id: str) -> list[CheckProfile]:
        items = await self._query(
            self._settings.cosmos_config_container,
            "SELECT * FROM c WHERE (c.tenantId = @tenant OR c.tenant_id = @tenant) AND (c.docType = 'check_profile' OR c.doc_type = 'check_profile')",
            [{"name": "@tenant", "value": tenant_id}],
        )
        if not items:
            return await self._fallback.list_profiles(tenant_id)
        return [CheckProfile.model_validate(item) for item in items]

    async def get_profile(self, tenant_id: str, profile_id: str) -> CheckProfile | None:
        profiles = await self.list_profiles(tenant_id)
        return next((item for item in profiles if item.id == profile_id), None)

    async def upsert_profile(self, profile: CheckProfile) -> CheckProfile:
        if self._client is None:
            return await self._fallback.upsert_profile(profile)
        await self._upsert(self._settings.cosmos_config_container, profile.model_dump(mode="json", by_alias=True))
        return profile

    async def list_suppressions(self, tenant_id: str, active_only: bool = False) -> list[SuppressionRule]:
        items = await self._query(
            self._settings.cosmos_config_container,
            "SELECT * FROM c WHERE (c.tenantId = @tenant OR c.tenant_id = @tenant) AND (c.docType = 'suppression_rule' OR c.doc_type = 'suppression_rule')",
            [{"name": "@tenant", "value": tenant_id}],
        )
        if not items:
            return await self._fallback.list_suppressions(tenant_id, active_only=active_only)
        suppressions = [SuppressionRule.model_validate(item) for item in items]
        if active_only:
            suppressions = [item for item in suppressions if item.is_active]
        return suppressions

    async def get_suppression(self, tenant_id: str, suppression_id: str) -> SuppressionRule | None:
        suppressions = await self.list_suppressions(tenant_id)
        return next((item for item in suppressions if item.id == suppression_id), None)

    async def upsert_suppression(self, suppression: SuppressionRule) -> SuppressionRule:
        if self._client is None:
            return await self._fallback.upsert_suppression(suppression)
        await self._upsert(self._settings.cosmos_config_container, suppression.model_dump(mode="json", by_alias=True))
        return suppression

    async def list_findings(
        self,
        tenant_id: str,
        *,
        status: Iterable[str] | None = None,
        severity: Iterable[str] | None = None,
        check_code: str | None = None,
        subscription_id: str | None = None,
        resource_group_name: str | None = None,
    ) -> list[Finding]:
        items = await self._query(
            self._settings.cosmos_findings_container,
            "SELECT * FROM c WHERE (c.tenantId = @tenant OR c.tenant_id = @tenant) AND (NOT IS_DEFINED(c.docType) OR c.docType = 'active_finding' OR c.doc_type = 'active_finding')",
            [{"name": "@tenant", "value": tenant_id}],
        )
        if not items:
            return await self._fallback.list_findings(
                tenant_id,
                status=status,
                severity=severity,
                check_code=check_code,
                subscription_id=subscription_id,
                resource_group_name=resource_group_name,
            )
        findings = [Finding.model_validate(item) for item in items]
        if status is not None:
            wanted = {str(item) for item in status}
            findings = [item for item in findings if item.status.value in wanted]
        if severity is not None:
            wanted = {str(item) for item in severity}
            findings = [item for item in findings if item.severity.value in wanted]
        if check_code is not None:
            findings = [item for item in findings if item.check_code == check_code]
        if subscription_id is not None:
            findings = [item for item in findings if item.subscription_id == subscription_id]
        if resource_group_name is not None:
            findings = [item for item in findings if item.resource_group_name == resource_group_name]
        return sorted(findings, key=lambda item: item.last_seen_at, reverse=True)

    async def get_finding(self, tenant_id: str, finding_id: str) -> Finding | None:
        findings = await self.list_findings(tenant_id)
        return next((item for item in findings if item.id == finding_id), None)

    async def upsert_finding(self, finding: Finding) -> Finding:
        if self._client is None:
            return await self._fallback.upsert_finding(finding)
        await self._upsert(self._settings.cosmos_findings_container, finding.model_dump(mode="json", by_alias=True))
        return finding

    async def list_events(self, tenant_id: str, finding_key: str | None = None) -> list[FindingEvent]:
        items = await self._query(
            self._settings.cosmos_events_container,
            "SELECT * FROM c WHERE (c.tenantId = @tenant OR c.tenant_id = @tenant) AND (NOT IS_DEFINED(c.docType) OR c.docType = 'finding_event' OR c.doc_type = 'finding_event')",
            [{"name": "@tenant", "value": tenant_id}],
        )
        if not items:
            return await self._fallback.list_events(tenant_id, finding_key)
        events = [FindingEvent.model_validate(item) for item in items]
        if finding_key is not None:
            events = [item for item in events if item.finding_key == finding_key]
        return sorted(events, key=lambda item: item.observed_at)

    async def append_event(self, event: FindingEvent) -> FindingEvent:
        if self._client is None:
            return await self._fallback.append_event(event)
        await self._upsert(self._settings.cosmos_events_container, event.model_dump(mode="json", by_alias=True))
        return event

    async def list_runs(self, tenant_id: str) -> list[MonitorRun]:
        items = await self._query(
            self._settings.cosmos_runs_container,
            "SELECT * FROM c WHERE (c.tenantId = @tenant OR c.tenant_id = @tenant) AND (c.docType = 'monitor_run' OR c.doc_type = 'monitor_run')",
            [{"name": "@tenant", "value": tenant_id}],
        )
        if not items:
            return await self._fallback.list_runs(tenant_id)
        return sorted((MonitorRun.model_validate(item) for item in items), key=lambda item: item.started_at, reverse=True)

    async def get_run(self, tenant_id: str, run_id: str) -> MonitorRun | None:
        runs = await self.list_runs(tenant_id)
        return next((item for item in runs if item.run_id == run_id), None)

    async def upsert_run(self, run: MonitorRun) -> MonitorRun:
        if self._client is None:
            return await self._fallback.upsert_run(run)
        await self._upsert(self._settings.cosmos_runs_container, run.model_dump(mode="json", by_alias=True))
        return run

    async def delete_run_lock(self, tenant_id: str) -> None:
        if self._client is None:
            await self._fallback.delete_run_lock(tenant_id)
            return
        await self._delete(self._settings.cosmos_runs_container, f"lock:{tenant_id}", tenant_id)
        if _Undefined is not None:
            await self._delete(self._settings.cosmos_runs_container, f"lock:{tenant_id}", _Undefined())

    async def acquire_run_lock(self, tenant_id: str, run_id: str) -> bool:
        if self._client is None:
            return await self._fallback.acquire_run_lock(tenant_id, run_id)
        container = await self._container(self._settings.cosmos_runs_container)
        if container is None:
            return False
        lock_doc = self._with_partition_fields(
            self._settings.cosmos_runs_container,
            {"id": f"lock:{tenant_id}", "docType": "run_lock", "tenantId": tenant_id, "runId": run_id, "ttl": 7200},
        )
        try:
            await container.create_item(lock_doc)
            return True
        except CosmosHttpResponseError:
            return False

    async def release_run_lock(self, tenant_id: str, run_id: str) -> None:
        if self._client is None:
            await self._fallback.release_run_lock(tenant_id, run_id)
            return
        await self._delete(self._settings.cosmos_runs_container, f"lock:{tenant_id}", tenant_id)
        if _Undefined is not None:
            await self._delete(self._settings.cosmos_runs_container, f"lock:{tenant_id}", _Undefined())

    async def get_inventory_snapshot(self, tenant_id: str) -> InventorySnapshot | None:
        items = await self._query(
            self._settings.cosmos_config_container,
            "SELECT * FROM c WHERE (c.tenantId = @tenant OR c.tenant_id = @tenant) AND (c.docType = 'inventory_snapshot' OR c.doc_type = 'inventory_snapshot')",
            [{"name": "@tenant", "value": tenant_id}],
        )
        if not items:
            return None
        return InventorySnapshot.model_validate(items[0])

    async def upsert_inventory_snapshot(self, snapshot: InventorySnapshot) -> None:
        if self._client is None:
            return
        await self._upsert(self._settings.cosmos_config_container, snapshot.model_dump(mode="json", by_alias=True))
