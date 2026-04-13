from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from app.domain.enums import FindingStatus, RunTriggerType, Severity
from app.domain.models import (
    AuthenticatedUser,
    CheckDefinition,
    InventorySummary,
    DashboardTrendPoint,
    DashboardSummary,
    Finding,
    FindingEvent,
    MonitorRun,
    ResourceGroupScope,
    SubscriptionScope,
    SuppressionRule,
)


class BaseSchema(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True, alias_generator=to_camel)


class HealthResponse(BaseSchema):
    status: str
    service: str
    version: str


class CurrentUserResponse(BaseSchema):
    subject: str
    tenant_id: str
    display_name: str
    email: str | None = None
    roles: list[str] = Field(default_factory=list)
    is_authenticated: bool = True


class SubscriptionUpsertRequest(BaseSchema):
    tenant_id: str | None = None
    subscription_id: str
    display_name: str
    enabled: bool = True
    management_group_id: str | None = None
    default_region: str | None = None
    tags: dict[str, str] = Field(default_factory=dict)
    resource_group_mode: Literal["allow_list", "all"] = "allow_list"
    resource_group_ids: list[str] = Field(default_factory=list)
    check_profile_id: str | None = None


class ResourceGroupUpsertRequest(BaseSchema):
    tenant_id: str | None = None
    subscription_id: str
    resource_group_name: str
    resource_group_id: str
    enabled: bool = True
    inherit_checks: bool = True
    override_checks: list[str] = Field(default_factory=list)
    tags: dict[str, str] = Field(default_factory=dict)


class CheckUpdateRequest(BaseSchema):
    default_severity: Severity | None = None
    enabled_by_default: bool | None = None
    parameters: dict[str, Any] | None = None
    category: str | None = None
    owner_team: str | None = None


class SuppressionUpsertRequest(BaseSchema):
    tenant_id: str | None = None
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


class FindingUpdateRequest(BaseSchema):
    status: FindingStatus | None = None
    acknowledged_by: str | None = None
    acknowledged_at: datetime | None = None
    note: str | None = None


class RunTriggerRequest(BaseSchema):
    trigger_type: RunTriggerType = RunTriggerType.MANUAL
    note: str | None = None


class FindingsQueryResponse(BaseSchema):
    items: list[Finding]
    count: int


class RunsQueryResponse(BaseSchema):
    items: list[MonitorRun]
    count: int


class SummaryResponse(BaseSchema):
    data: DashboardSummary


class TrendsResponse(BaseSchema):
    items: list[DashboardTrendPoint]


class InventorySummaryResponse(BaseSchema):
    data: InventorySummary


class CheckListResponse(BaseSchema):
    items: list[CheckDefinition]


class SubscriptionListResponse(BaseSchema):
    items: list[SubscriptionScope]


class ResourceGroupListResponse(BaseSchema):
    items: list[ResourceGroupScope]


class AzureResourceGroupDiscoveryItem(BaseSchema):
    name: str
    id: str
    location: str | None = None
    tags: dict[str, str] = Field(default_factory=dict)


class ResourceGroupDiscoveryResponse(BaseSchema):
    items: list[AzureResourceGroupDiscoveryItem]


class SuppressionListResponse(BaseSchema):
    items: list[SuppressionRule]


class EventListResponse(BaseSchema):
    items: list[FindingEvent]
