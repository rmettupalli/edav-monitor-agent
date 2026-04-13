from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from app.domain.enums import (
    CheckSourceType,
    FindingStatus,
    RunStatus,
    RunTriggerType,
    Severity,
)


def utc_now() -> datetime:
    return datetime.now(UTC)


class BaseDomainModel(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True, alias_generator=to_camel)


class SubscriptionScope(BaseDomainModel):
    id: str = Field(default_factory=lambda: f"sub:{uuid4()}")
    doc_type: Literal["subscription_target"] = "subscription_target"
    tenant_id: str
    subscription_id: str
    display_name: str
    enabled: bool = True
    management_group_id: str | None = None
    default_region: str | None = None
    tags: dict[str, str] = Field(default_factory=dict)
    resource_group_mode: Literal["allow_list", "all"] = "allow_list"
    resource_group_ids: list[str] = Field(default_factory=list)
    check_profile_id: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class ResourceGroupScope(BaseDomainModel):
    id: str = Field(default_factory=lambda: f"rg:{uuid4()}")
    doc_type: Literal["resource_group_target"] = "resource_group_target"
    tenant_id: str
    subscription_id: str
    resource_group_name: str
    resource_group_id: str
    enabled: bool = True
    inherit_checks: bool = True
    override_checks: list[str] = Field(default_factory=list)
    tags: dict[str, str] = Field(default_factory=dict)
    updated_at: datetime = Field(default_factory=utc_now)


class CheckDefinition(BaseDomainModel):
    id: str = Field(default_factory=lambda: f"check:{uuid4()}")
    doc_type: Literal["check_definition"] = "check_definition"
    tenant_id: str
    check_code: str
    category: str
    source_type: CheckSourceType
    default_severity: Severity = Severity.HIGH
    enabled_by_default: bool = True
    query_scope: Literal["subscription_or_rg", "subscription", "tenant"] = "subscription_or_rg"
    parameters: dict[str, Any] = Field(default_factory=dict)
    dedupe_fields: list[str] = Field(default_factory=list)
    owner_team: str | None = None
    updated_at: datetime = Field(default_factory=utc_now)


class CheckProfile(BaseDomainModel):
    id: str = Field(default_factory=lambda: f"profile:{uuid4()}")
    doc_type: Literal["check_profile"] = "check_profile"
    tenant_id: str
    name: str
    enabled_checks: list[str] = Field(default_factory=list)
    severity_overrides: dict[str, Severity] = Field(default_factory=dict)
    parameters: dict[str, dict[str, Any]] = Field(default_factory=dict)
    updated_at: datetime = Field(default_factory=utc_now)


class SuppressionRule(BaseDomainModel):
    id: str = Field(default_factory=lambda: f"suppress:{uuid4()}")
    doc_type: Literal["suppression_rule"] = "suppression_rule"
    tenant_id: str
    rule_type: Literal["suppression", "exception"] = "suppression"
    scope_type: Literal["resource", "resource_group", "subscription", "tenant"] = "resource"
    check_code: str
    reason: str
    subscription_id: str | None = None
    resource_group_name: str | None = None
    resource_id: str | None = None
    resource_type: str | None = None
    created_by: str
    expires_at: datetime | None = None
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    @property
    def is_active(self) -> bool:
        return self.expires_at is None or self.expires_at > utc_now()


class FindingAcknowledgement(BaseDomainModel):
    is_acknowledged: bool = False
    acknowledged_by: str | None = None
    acknowledged_at: datetime | None = None
    note: str | None = None


class FindingSuppressionState(BaseDomainModel):
    is_suppressed: bool = False
    rule_id: str | None = None


class FindingExceptionState(BaseDomainModel):
    is_exempted: bool = False
    rule_id: str | None = None
    message: str | None = None


class FindingEvidence(BaseDomainModel):
    query_source: CheckSourceType
    fields: dict[str, Any] = Field(default_factory=dict)


class Finding(BaseDomainModel):
    id: str = Field(default_factory=lambda: f"finding:{uuid4()}")
    doc_type: Literal["active_finding"] = "active_finding"
    tenant_id: str
    finding_key: str
    status: FindingStatus = FindingStatus.OPEN
    severity: Severity = Severity.HIGH
    check_code: str
    category: str
    subscription_id: str
    subscription_name: str | None = None
    resource_group_name: str | None = None
    resource_id: str
    resource_type: str
    resource_name: str | None = None
    problem_discriminator: str
    title: str
    summary: str
    first_seen_at: datetime = Field(default_factory=utc_now)
    last_seen_at: datetime = Field(default_factory=utc_now)
    last_run_id: str
    occurrence_count: int = 1
    suppression: FindingSuppressionState = Field(default_factory=FindingSuppressionState)
    exception: FindingExceptionState = Field(default_factory=FindingExceptionState)
    acknowledgement: FindingAcknowledgement = Field(default_factory=FindingAcknowledgement)
    evidence: FindingEvidence
    portal_url: str | None = None
    updated_at: datetime = Field(default_factory=utc_now)
    resolved_at: datetime | None = None
    closure_reason: Literal["fixed", "out_of_scope", "manual"] | None = None
    ttl: int | None = None

    def mark_observed(self, run_id: str) -> None:
        self.occurrence_count += 1
        self.last_run_id = run_id
        self.last_seen_at = utc_now()
        self.updated_at = utc_now()

    def mark_closed(self, reason: Literal["fixed", "out_of_scope", "manual"] = "fixed") -> None:
        self.status = FindingStatus.CLOSED
        self.closure_reason = reason
        self.resolved_at = utc_now()
        self.ttl = int(timedelta(days=30).total_seconds())
        self.updated_at = utc_now()

    def mark_out_of_scope(self) -> None:
        self.status = FindingStatus.OUT_OF_SCOPE
        self.closure_reason = "out_of_scope"
        self.resolved_at = None
        self.ttl = None
        self.updated_at = utc_now()


class FindingEvent(BaseDomainModel):
    id: str = Field(default_factory=lambda: f"event:{uuid4()}")
    doc_type: Literal["finding_event"] = "finding_event"
    tenant_id: str
    run_id: str
    finding_key: str
    event_type: Literal["new", "observed", "acknowledged", "suppressed", "exempted", "out_of_scope", "resolved", "closed"]
    status_after_event: FindingStatus
    severity: Severity
    check_code: str
    subscription_id: str
    resource_group_name: str | None = None
    resource_id: str
    observed_at: datetime = Field(default_factory=utc_now)
    evidence: dict[str, Any] = Field(default_factory=dict)


class RunScopeCounts(BaseDomainModel):
    subscriptions_scanned: int = 0
    resource_groups_scanned: int = 0
    resources_evaluated: int = 0


class RunFindingCounts(BaseDomainModel):
    open: int = 0
    new: int = 0
    exempted: int = 0
    out_of_scope: int = 0
    closed: int = 0
    critical: int = 0
    high: int = 0
    medium: int = 0
    low: int = 0
    info: int = 0


class RunCheckResult(BaseDomainModel):
    check_code: str
    status: RunStatus
    finding_count: int = 0
    duration_ms: int = 0


class MonitorRun(BaseDomainModel):
    id: str = Field(default_factory=lambda: f"run:{uuid4()}")
    doc_type: Literal["monitor_run"] = "monitor_run"
    tenant_id: str
    run_id: str
    trigger_type: RunTriggerType
    started_at: datetime = Field(default_factory=utc_now)
    completed_at: datetime | None = None
    status: RunStatus = RunStatus.QUEUED
    scope_counts: RunScopeCounts = Field(default_factory=RunScopeCounts)
    finding_counts: RunFindingCounts = Field(default_factory=RunFindingCounts)
    check_results: list[RunCheckResult] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    created_by: str | None = None
    notes: str | None = None


class DashboardSummary(BaseDomainModel):
    tenant_id: str
    total_subscriptions: int
    total_resource_groups: int
    open_findings: int
    exempted_findings: int = 0
    out_of_scope_findings: int = 0
    closed_findings: int = 0
    critical_findings: int
    high_findings: int
    last_run: MonitorRun | None = None
    next_run_at: datetime | None = None


class DashboardTrendPoint(BaseDomainModel):
    date: datetime
    open_findings: int = 0
    new_findings: int = 0
    closed_findings: int = 0
    critical_findings: int = 0


class InventorySubscriptionCount(BaseDomainModel):
    subscription_id: str
    subscription_name: str
    total_resources: int = 0


class InventoryResourceTypeCount(BaseDomainModel):
    category_key: str
    label: str
    total_resources: int = 0


class InventorySummary(BaseDomainModel):
    tenant_id: str
    total_resources: int = 0
    total_subscriptions: int = 0
    total_resource_groups: int = 0
    generated_at: datetime = Field(default_factory=utc_now)
    error_message: str | None = None
    subscriptions: list[InventorySubscriptionCount] = Field(default_factory=list)
    resource_types: list[InventoryResourceTypeCount] = Field(default_factory=list)


class InventorySnapshot(BaseDomainModel):
    id: str = Field(default_factory=lambda: "inventory_snapshot:latest")
    doc_type: Literal["inventory_snapshot"] = "inventory_snapshot"
    tenant_id: str
    run_id: str | None = None
    summary: InventorySummary
    created_at: datetime = Field(default_factory=utc_now)


class AuthenticatedUser(BaseDomainModel):
    subject: str
    tenant_id: str
    display_name: str
    email: str | None = None
    roles: list[str] = Field(default_factory=list)
    is_authenticated: bool = True


class RunExecutionResult(BaseDomainModel):
    run: MonitorRun
    findings: list[Finding] = Field(default_factory=list)
    events: list[FindingEvent] = Field(default_factory=list)
    notes: str | None = None
