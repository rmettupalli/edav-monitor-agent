from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from typing import Any

from app.domain.enums import CheckSourceType, FindingStatus, RunStatus, RunTriggerType, Severity
from app.domain.models import (
    CheckDefinition,
    CheckProfile,
    Finding,
    FindingAcknowledgement,
    FindingEvent,
    FindingSuppressionState,
    MonitorRun,
    ResourceGroupScope,
    RunCheckResult,
    RunExecutionResult,
    RunFindingCounts,
    RunScopeCounts,
    SubscriptionScope,
    SuppressionRule,
    utc_now,
)


class InMemoryMonitoringRepository:
    """Simple in-memory repository used until infrastructure-backed implementations are wired in."""

    def __init__(self, tenant_id: str) -> None:
        self._tenant_id = tenant_id
        self._subscriptions: dict[str, dict[str, SubscriptionScope]] = defaultdict(dict)
        self._resource_groups: dict[str, dict[str, ResourceGroupScope]] = defaultdict(dict)
        self._checks: dict[str, dict[str, CheckDefinition]] = defaultdict(dict)
        self._profiles: dict[str, dict[str, CheckProfile]] = defaultdict(dict)
        self._suppressions: dict[str, dict[str, SuppressionRule]] = defaultdict(dict)
        self._findings: dict[str, dict[str, Finding]] = defaultdict(dict)
        self._events: dict[str, list[FindingEvent]] = defaultdict(list)
        self._runs: dict[str, dict[str, MonitorRun]] = defaultdict(dict)
        self._run_locks: dict[str, str] = {}
        self._inventory_snapshot: dict[str, Any] = {}
        self._seed_defaults()

    def _seed_defaults(self) -> None:
        subscription = SubscriptionScope(
            id="sub:1071a2c5-75b6-4059-be02-682d40890dde",
            tenant_id=self._tenant_id,
            subscription_id="1071a2c5-75b6-4059-be02-682d40890dde",
            display_name="EDAV Prod",
            default_region="eastus2",
            resource_group_ids=["/subscriptions/1071a2c5-75b6-4059-be02-682d40890dde/resourceGroups/ocio-dav-prd"],
            check_profile_id="profile:default-prod",
        )
        resource_group = ResourceGroupScope(
            id="rg:1071a2c5-75b6-4059-be02-682d40890dde:ocio-dav-prd",
            tenant_id=self._tenant_id,
            subscription_id=subscription.subscription_id,
            resource_group_name="ocio-dav-prd",
            resource_group_id="/subscriptions/1071a2c5-75b6-4059-be02-682d40890dde/resourceGroups/ocio-dav-prd",
        )
        check_definitions = [
            CheckDefinition(
                tenant_id=self._tenant_id,
                check_code="disconnected_private_endpoints",
                category="network",
                source_type=CheckSourceType.RESOURCE_GRAPH,
                default_severity=Severity.CRITICAL,
                query_scope="subscription_or_rg",
                dedupe_fields=["resource_id", "problem_discriminator"],
            ),
            CheckDefinition(
                tenant_id=self._tenant_id,
                check_code="unattached_managed_disks",
                category="storage",
                source_type=CheckSourceType.RESOURCE_GRAPH,
                default_severity=Severity.HIGH,
                query_scope="subscription_or_rg",
                dedupe_fields=["resource_id", "problem_discriminator"],
            ),
            CheckDefinition(
                tenant_id=self._tenant_id,
                check_code="public_network_enabled_resources",
                category="network",
                source_type=CheckSourceType.RESOURCE_GRAPH,
                default_severity=Severity.HIGH,
                query_scope="subscription_or_rg",
                dedupe_fields=["resource_id", "problem_discriminator"],
            ),
            CheckDefinition(
                tenant_id=self._tenant_id,
                check_code="deallocated_virtual_machines",
                category="compute",
                source_type=CheckSourceType.RESOURCE_GRAPH,
                default_severity=Severity.MEDIUM,
                query_scope="subscription_or_rg",
                dedupe_fields=["resource_id", "problem_discriminator"],
            ),
            CheckDefinition(
                tenant_id=self._tenant_id,
                check_code="orphaned_network_security_groups",
                category="network",
                source_type=CheckSourceType.RESOURCE_GRAPH,
                default_severity=Severity.MEDIUM,
                query_scope="subscription_or_rg",
                dedupe_fields=["resource_id", "problem_discriminator"],
            ),
            CheckDefinition(
                tenant_id=self._tenant_id,
                check_code="critical_alerts_v1",
                category="monitoring",
                source_type=CheckSourceType.ALERTS,
                default_severity=Severity.CRITICAL,
                query_scope="subscription",
                dedupe_fields=["resource_id", "problem_discriminator"],
            ),
        ]
        profile = CheckProfile(
            id="profile:default-prod",
            tenant_id=self._tenant_id,
            name="Default Prod",
            enabled_checks=[item.check_code for item in check_definitions],
            severity_overrides={},
        )
        self._subscriptions[subscription.tenant_id][subscription.subscription_id] = subscription
        self._resource_groups[resource_group.tenant_id][resource_group.resource_group_id] = resource_group
        for item in check_definitions:
            self._checks[item.tenant_id][item.check_code] = item
        self._profiles[profile.tenant_id][profile.id] = profile

        df_exception = SuppressionRule(
            id="suppress:df-public-access",
            tenant_id=self._tenant_id,
            rule_type="exception",
            scope_type="tenant",
            check_code="public_network_enabled_resources",
            reason="Data Factory requires public network access for Azure IR and managed VNet connectivity.",
            resource_type="microsoft.datafactory/factories",
            created_by="EDAV Platform Team",
        )
        self._suppressions[df_exception.tenant_id][df_exception.id] = df_exception

    async def list_subscriptions(self, tenant_id: str) -> list[SubscriptionScope]:
        return sorted(self._subscriptions[tenant_id].values(), key=lambda item: item.display_name)

    async def get_subscription(self, tenant_id: str, subscription_id: str) -> SubscriptionScope | None:
        return self._subscriptions[tenant_id].get(subscription_id)

    async def upsert_subscription(self, subscription: SubscriptionScope) -> SubscriptionScope:
        self._subscriptions[subscription.tenant_id][subscription.subscription_id] = subscription
        return subscription

    async def list_resource_groups(self, tenant_id: str, subscription_id: str | None = None) -> list[ResourceGroupScope]:
        resource_groups = list(self._resource_groups[tenant_id].values())
        if subscription_id is not None:
            resource_groups = [item for item in resource_groups if item.subscription_id == subscription_id]
        return sorted(resource_groups, key=lambda item: item.resource_group_name)

    async def get_resource_group(self, tenant_id: str, resource_group_id: str) -> ResourceGroupScope | None:
        return self._resource_groups[tenant_id].get(resource_group_id)

    async def upsert_resource_group(self, resource_group: ResourceGroupScope) -> ResourceGroupScope:
        self._resource_groups[resource_group.tenant_id][resource_group.resource_group_id] = resource_group
        return resource_group

    async def list_checks(self, tenant_id: str) -> list[CheckDefinition]:
        return sorted(self._checks[tenant_id].values(), key=lambda item: item.check_code)

    async def get_check(self, tenant_id: str, check_code: str) -> CheckDefinition | None:
        return self._checks[tenant_id].get(check_code)

    async def upsert_check(self, check: CheckDefinition) -> CheckDefinition:
        self._checks[check.tenant_id][check.check_code] = check
        return check

    async def list_profiles(self, tenant_id: str) -> list[CheckProfile]:
        return sorted(self._profiles[tenant_id].values(), key=lambda item: item.name)

    async def get_profile(self, tenant_id: str, profile_id: str) -> CheckProfile | None:
        return self._profiles[tenant_id].get(profile_id)

    async def upsert_profile(self, profile: CheckProfile) -> CheckProfile:
        self._profiles[profile.tenant_id][profile.id] = profile
        return profile

    async def list_suppressions(self, tenant_id: str, active_only: bool = False) -> list[SuppressionRule]:
        suppressions = list(self._suppressions[tenant_id].values())
        if active_only:
            suppressions = [item for item in suppressions if item.is_active]
        return sorted(suppressions, key=lambda item: item.created_at, reverse=True)

    async def get_suppression(self, tenant_id: str, suppression_id: str) -> SuppressionRule | None:
        return self._suppressions[tenant_id].get(suppression_id)

    async def upsert_suppression(self, suppression: SuppressionRule) -> SuppressionRule:
        self._suppressions[suppression.tenant_id][suppression.id] = suppression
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
        findings = list(self._findings[tenant_id].values())
        if status is not None:
            statuses = {item for item in status}
            findings = [item for item in findings if item.status.value in statuses]
        if severity is not None:
            severities = {item for item in severity}
            findings = [item for item in findings if item.severity.value in severities]
        if check_code is not None:
            findings = [item for item in findings if item.check_code == check_code]
        if subscription_id is not None:
            findings = [item for item in findings if item.subscription_id == subscription_id]
        if resource_group_name is not None:
            findings = [item for item in findings if item.resource_group_name == resource_group_name]
        return sorted(findings, key=lambda item: item.last_seen_at, reverse=True)

    async def get_finding(self, tenant_id: str, finding_id: str) -> Finding | None:
        return self._findings[tenant_id].get(finding_id)

    async def upsert_finding(self, finding: Finding) -> Finding:
        self._findings[finding.tenant_id][finding.id] = finding
        return finding

    async def list_events(self, tenant_id: str, finding_key: str | None = None) -> list[FindingEvent]:
        events = list(self._events[tenant_id])
        if finding_key is not None:
            events = [item for item in events if item.finding_key == finding_key]
        return sorted(events, key=lambda item: item.observed_at)

    async def append_event(self, event: FindingEvent) -> FindingEvent:
        self._events[event.tenant_id].append(event)
        return event

    async def list_runs(self, tenant_id: str) -> list[MonitorRun]:
        return sorted(self._runs[tenant_id].values(), key=lambda item: item.started_at, reverse=True)

    async def get_run(self, tenant_id: str, run_id: str) -> MonitorRun | None:
        return self._runs[tenant_id].get(run_id)

    async def upsert_run(self, run: MonitorRun) -> MonitorRun:
        self._runs[run.tenant_id][run.run_id] = run
        return run

    async def delete_run_lock(self, tenant_id: str) -> None:
        self._run_locks.pop(tenant_id, None)

    async def acquire_run_lock(self, tenant_id: str, run_id: str) -> bool:
        if self._run_locks.get(tenant_id):
            return False
        self._run_locks[tenant_id] = run_id
        return True

    async def release_run_lock(self, tenant_id: str, run_id: str) -> None:
        if self._run_locks.get(tenant_id) == run_id:
            self._run_locks.pop(tenant_id, None)

    async def get_inventory_snapshot(self, tenant_id: str):
        return self._inventory_snapshot.get(tenant_id)

    async def upsert_inventory_snapshot(self, snapshot) -> None:
        self._inventory_snapshot[snapshot.tenant_id] = snapshot


class NoopMonitoringOrchestrator:
    async def execute(
        self,
        *,
        tenant_id: str,
        triggered_by: str | None,
        trigger_type: str,
    ) -> RunExecutionResult:
        run = MonitorRun(
            tenant_id=tenant_id,
            run_id=f"{utc_now().date().isoformat()}:{trigger_type}",
            trigger_type=RunTriggerType(trigger_type),
            status=RunStatus.COMPLETED,
            completed_at=utc_now(),
            created_by=triggered_by,
            notes="No monitoring backend configured.",
            scope_counts=RunScopeCounts(),
            finding_counts=RunFindingCounts(),
            check_results=[RunCheckResult(check_code="noop", status=RunStatus.COMPLETED)],
        )
        return RunExecutionResult(run=run, findings=[], events=[], notes=run.notes)
