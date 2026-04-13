from __future__ import annotations

from time import perf_counter

from app.application.contracts import MonitoringRepository
from app.config.settings import Settings
from app.domain.enums import FindingStatus, RunStatus, RunTriggerType, Severity
from app.domain.models import Finding, FindingEvent, InventorySnapshot, MonitorRun, RunCheckResult, RunExecutionResult, RunFindingCounts, RunScopeCounts, utc_now
from app.infrastructure.azure.monitor_client import AzureMonitorQueryClient, NullMonitorQueryClient
from app.infrastructure.azure.resource_graph_client import AzureResourceGraphQueryClient, NullResourceGraphQueryClient
from app.infrastructure.azure.resource_manager_client import AzureResourceManagerClient, NullResourceManagerClient
from app.monitoring.checks.base import CheckContext
from app.monitoring.registry import build_default_checks


class DefaultMonitoringOrchestrator:
    def __init__(
        self,
        *,
        repository: MonitoringRepository,
        resource_graph_client: AzureResourceGraphQueryClient | NullResourceGraphQueryClient,
        resource_manager_client: AzureResourceManagerClient | NullResourceManagerClient,
        monitor_client: AzureMonitorQueryClient | NullMonitorQueryClient,
        settings: Settings,
    ) -> None:
        self._repository = repository
        self._resource_graph_client = resource_graph_client
        self._resource_manager_client = resource_manager_client
        self._monitor_client = monitor_client
        self._settings = settings

    async def execute(self, *, tenant_id: str, triggered_by: str | None, trigger_type: str) -> RunExecutionResult:
        started_at = utc_now()
        run_id = f"{started_at.date().isoformat()}:{trigger_type}"
        subscriptions = [item for item in await self._repository.list_subscriptions(tenant_id) if item.enabled]
        resource_groups = [item for item in await self._repository.list_resource_groups(tenant_id) if item.enabled]
        in_scope_subscription_ids = {item.subscription_id for item in subscriptions}
        in_scope_resource_groups = {(item.subscription_id, item.resource_group_name.lower()) for item in resource_groups}
        suppressions = await self._repository.list_suppressions(tenant_id, active_only=True)
        configured_checks = {item.check_code: item for item in await self._repository.list_checks(tenant_id)}
        existing_findings = await self._repository.list_findings(tenant_id)
        findings_by_key = {item.finding_key: item for item in existing_findings}
        touched_keys: set[str] = set()
        changed_findings: list[Finding] = []
        events: list[FindingEvent] = []
        check_results: list[RunCheckResult] = []
        errors: list[str] = []
        successful_check_codes: set[str] = set()

        run = MonitorRun(
            tenant_id=tenant_id,
            run_id=run_id,
            trigger_type=RunTriggerType(trigger_type),
            status=RunStatus.RUNNING,
            started_at=started_at,
            created_by=triggered_by,
            scope_counts=RunScopeCounts(subscriptions_scanned=len(subscriptions), resource_groups_scanned=len(resource_groups)),
        )
        await self._repository.upsert_run(run)

        for check in build_default_checks():
            definition = configured_checks.get(check.code)
            if definition is None or not definition.enabled_by_default:
                continue

            context = CheckContext(
                tenant_id=tenant_id,
                run_id=run_id,
                subscriptions=subscriptions,
                resource_groups=resource_groups,
                check_definition=definition,
                suppressions=suppressions,
                resource_graph_client=self._resource_graph_client,
                resource_manager_client=self._resource_manager_client,
                monitor_client=self._monitor_client,
            )

            started = perf_counter()
            try:
                findings = await check.execute(context)
                finding_count = await self._persist_findings(
                    tenant_id=tenant_id,
                    run_id=run_id,
                    findings=findings,
                    suppressions=suppressions,
                    findings_by_key=findings_by_key,
                    changed_findings=changed_findings,
                    events=events,
                    touched_keys=touched_keys,
                )
                check_results.append(
                    RunCheckResult(
                        check_code=check.code,
                        status=RunStatus.COMPLETED,
                        finding_count=finding_count,
                        duration_ms=int((perf_counter() - started) * 1000),
                    )
                )
                successful_check_codes.add(check.code)
            except Exception as exc:  # pragma: no cover - defensive
                errors.append(f"{check.code}: {exc}")
                check_results.append(
                    RunCheckResult(
                        check_code=check.code,
                        status=RunStatus.FAILED,
                        duration_ms=int((perf_counter() - started) * 1000),
                    )
                )

        closed_count = await self._resolve_stale_findings(
            tenant_id=tenant_id,
            run_id=run_id,
            findings_by_key=findings_by_key,
            touched_keys=touched_keys,
            successful_check_codes=successful_check_codes,
            in_scope_subscription_ids=in_scope_subscription_ids,
            in_scope_resource_groups=in_scope_resource_groups,
            changed_findings=changed_findings,
            events=events,
        )

        run.status = RunStatus.PARTIAL if errors else RunStatus.COMPLETED
        run.completed_at = utc_now()
        run.errors = errors
        run.check_results = check_results
        run.finding_counts = self._count_findings(changed_findings, closed_count)
        run.scope_counts.resources_evaluated = len(changed_findings)
        run.notes = "Daily monitoring scan completed."
        await self._repository.upsert_run(run)

        await self._snapshot_inventory(tenant_id=tenant_id, run_id=run_id)

        return RunExecutionResult(run=run, findings=changed_findings, events=events, notes=run.notes)

    async def _persist_findings(
        self,
        *,
        tenant_id: str,
        run_id: str,
        findings: list[Finding],
        suppressions,
        findings_by_key: dict[str, Finding],
        changed_findings: list[Finding],
        events: list[FindingEvent],
        touched_keys: set[str],
    ) -> int:
        count = 0
        for finding in findings:
            matching_rule = next((item for item in suppressions if self._matches_rule(item, finding)), None)
            if matching_rule:
                if matching_rule.rule_type == "exception":
                    finding.status = FindingStatus.EXEMPTED
                    finding.exception.is_exempted = True
                    finding.exception.rule_id = matching_rule.id
                    finding.exception.message = matching_rule.reason
                else:
                    finding.status = FindingStatus.EXEMPTED
                    finding.suppression.is_suppressed = True
                    finding.suppression.rule_id = matching_rule.id
                    finding.exception.is_exempted = True
                    finding.exception.rule_id = matching_rule.id
                    finding.exception.message = matching_rule.reason

            existing = findings_by_key.get(finding.finding_key)
            event_type = "exempted" if finding.status == FindingStatus.EXEMPTED else "new"
            if existing is not None:
                existing.mark_observed(run_id)
                existing.status = finding.status
                existing.severity = finding.severity
                existing.summary = finding.summary
                existing.title = finding.title
                existing.evidence = finding.evidence
                existing.portal_url = finding.portal_url
                existing.suppression = finding.suppression
                existing.exception = finding.exception
                finding = existing
                event_type = "exempted" if finding.status == FindingStatus.EXEMPTED else "observed"

            await self._repository.upsert_finding(finding)
            findings_by_key[finding.finding_key] = finding
            touched_keys.add(finding.finding_key)
            changed_findings.append(finding)
            event = FindingEvent(
                tenant_id=tenant_id,
                run_id=run_id,
                finding_key=finding.finding_key,
                event_type=event_type,
                status_after_event=finding.status,
                severity=finding.severity,
                check_code=finding.check_code,
                subscription_id=finding.subscription_id,
                resource_group_name=finding.resource_group_name,
                resource_id=finding.resource_id,
                evidence=finding.evidence.fields,
            )
            await self._repository.append_event(event)
            events.append(event)
            count += 1
        return count

    @staticmethod
    def _matches_rule(rule, finding: Finding) -> bool:
        if rule.check_code != finding.check_code:
            return False
        if rule.subscription_id and rule.subscription_id != finding.subscription_id:
            return False
        if rule.resource_group_name and rule.resource_group_name != finding.resource_group_name:
            return False
        if rule.resource_id and rule.resource_id != finding.resource_id:
            return False
        if rule.resource_type and rule.resource_type.lower() != finding.resource_type.lower():
            return False
        return True

    async def _resolve_stale_findings(
        self,
        *,
        tenant_id: str,
        run_id: str,
        findings_by_key: dict[str, Finding],
        touched_keys: set[str],
        successful_check_codes: set[str],
        in_scope_subscription_ids: set[str],
        in_scope_resource_groups: set[tuple[str, str]],
        changed_findings: list[Finding],
        events: list[FindingEvent],
    ) -> int:
        closed = 0
        for finding_key, finding in list(findings_by_key.items()):
            if (
                finding_key in touched_keys
                or finding.status == FindingStatus.CLOSED
                or finding.check_code not in successful_check_codes
            ):
                continue
            if self._is_in_scope(
                finding=finding,
                in_scope_subscription_ids=in_scope_subscription_ids,
                in_scope_resource_groups=in_scope_resource_groups,
            ):
                finding.mark_closed("fixed")
                event_type = "closed"
                closed += 1
            else:
                finding.mark_out_of_scope()
                event_type = "out_of_scope"
            await self._repository.upsert_finding(finding)
            event = FindingEvent(
                tenant_id=tenant_id,
                run_id=run_id,
                finding_key=finding.finding_key,
                event_type=event_type,
                status_after_event=finding.status,
                severity=finding.severity,
                check_code=finding.check_code,
                subscription_id=finding.subscription_id,
                resource_group_name=finding.resource_group_name,
                resource_id=finding.resource_id,
                evidence=finding.evidence.fields,
            )
            await self._repository.append_event(event)
            changed_findings.append(finding)
            events.append(event)
        return closed

    @staticmethod
    def _is_in_scope(
        *,
        finding: Finding,
        in_scope_subscription_ids: set[str],
        in_scope_resource_groups: set[tuple[str, str]],
    ) -> bool:
        if finding.subscription_id not in in_scope_subscription_ids:
            return False
        if not in_scope_resource_groups:
            return True
        if not finding.resource_group_name:
            return False
        return (finding.subscription_id, finding.resource_group_name.lower()) in in_scope_resource_groups

    def _count_findings(self, findings: list[Finding], closed_count: int) -> RunFindingCounts:
        counts = RunFindingCounts()
        for item in findings:
            if item.status == FindingStatus.OPEN:
                counts.open += 1
            if item.status == FindingStatus.EXEMPTED:
                counts.exempted += 1
            if item.status == FindingStatus.OUT_OF_SCOPE:
                counts.out_of_scope += 1
            if item.severity == Severity.CRITICAL:
                counts.critical += 1
            elif item.severity == Severity.HIGH:
                counts.high += 1
            elif item.severity == Severity.MEDIUM:
                counts.medium += 1
            elif item.severity == Severity.LOW:
                counts.low += 1
            else:
                counts.info += 1
        counts.closed = closed_count
        counts.new = max(
            0,
            len([item for item in findings if item.occurrence_count <= 1 and item.status not in {FindingStatus.CLOSED, FindingStatus.OUT_OF_SCOPE}]) - closed_count,
        )
        return counts

    async def _snapshot_inventory(self, *, tenant_id: str, run_id: str) -> None:
        try:
            from app.application.services.dashboard_service import DashboardService

            dashboard = DashboardService(
                repository=self._repository,
                settings=self._settings,
                resource_graph_client=self._resource_graph_client,
            )
            summary = await dashboard.build_inventory_summary(tenant_id)
            snapshot = InventorySnapshot(
                tenant_id=tenant_id,
                run_id=run_id,
                summary=summary,
            )
            await self._repository.upsert_inventory_snapshot(snapshot)
        except Exception:
            pass
