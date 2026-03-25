from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status

from app.api.dependencies import get_context_service, require_roles
from app.api.schemas import ResourceGroupDiscoveryResponse, ResourceGroupListResponse, ResourceGroupUpsertRequest
from app.application.services.context_service import ContextService
from app.domain.enums import AppRole
from app.domain.models import AuthenticatedUser, ResourceGroupScope

router = APIRouter(tags=["resource-groups"])


@router.get("/resource-groups", response_model=ResourceGroupListResponse)
async def list_resource_groups(
    subscription_id: str | None = Query(default=None, alias="subscriptionId"),
    user: AuthenticatedUser = Depends(require_roles(AppRole.READER)),
    service: ContextService = Depends(get_context_service),
) -> ResourceGroupListResponse:
    return ResourceGroupListResponse(items=await service.list_resource_groups(user.tenant_id, subscription_id))


@router.get("/resource-groups/discover", response_model=ResourceGroupDiscoveryResponse)
async def discover_resource_groups(
    subscription_id: str = Query(..., min_length=1, alias="subscriptionId"),
    user: AuthenticatedUser = Depends(require_roles(AppRole.READER)),
    service: ContextService = Depends(get_context_service),
) -> ResourceGroupDiscoveryResponse:
    _ = user
    return ResourceGroupDiscoveryResponse(items=await service.discover_resource_groups(subscription_id))


@router.post("/resource-groups", response_model=ResourceGroupScope, status_code=status.HTTP_201_CREATED)
async def upsert_resource_group(
    payload: ResourceGroupUpsertRequest,
    user: AuthenticatedUser = Depends(require_roles(AppRole.ADMIN, AppRole.OPERATOR)),
    service: ContextService = Depends(get_context_service),
) -> ResourceGroupScope:
    resource_group = ResourceGroupScope(
        id=f"rg:{payload.subscription_id}:{payload.resource_group_name}",
        tenant_id=user.tenant_id,
        subscription_id=payload.subscription_id,
        resource_group_name=payload.resource_group_name,
        resource_group_id=payload.resource_group_id,
        enabled=payload.enabled,
        inherit_checks=payload.inherit_checks,
        override_checks=payload.override_checks,
        tags=payload.tags,
    )
    return await service.upsert_resource_group(resource_group)
