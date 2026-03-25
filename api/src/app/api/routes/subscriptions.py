from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_context_service, require_roles
from app.api.schemas import SubscriptionListResponse, SubscriptionUpsertRequest
from app.application.services.context_service import ContextService
from app.domain.enums import AppRole
from app.domain.models import AuthenticatedUser, SubscriptionScope

router = APIRouter(tags=["subscriptions"])


@router.get("/subscriptions", response_model=SubscriptionListResponse)
async def list_subscriptions(
    user: AuthenticatedUser = Depends(require_roles(AppRole.READER)),
    service: ContextService = Depends(get_context_service),
) -> SubscriptionListResponse:
    return SubscriptionListResponse(items=await service.list_subscriptions(user.tenant_id))


@router.post("/subscriptions", response_model=SubscriptionScope, status_code=status.HTTP_201_CREATED)
async def upsert_subscription(
    payload: SubscriptionUpsertRequest,
    user: AuthenticatedUser = Depends(require_roles(AppRole.ADMIN, AppRole.OPERATOR)),
    service: ContextService = Depends(get_context_service),
) -> SubscriptionScope:
    existing = await service.list_subscriptions(user.tenant_id)
    current = next((item for item in existing if item.subscription_id == payload.subscription_id), None)
    subscription = current or SubscriptionScope(
        id=f"sub:{payload.subscription_id}",
        tenant_id=user.tenant_id,
        subscription_id=payload.subscription_id,
        display_name=payload.display_name,
    )
    subscription.tenant_id = user.tenant_id
    subscription.subscription_id = payload.subscription_id
    subscription.display_name = payload.display_name
    subscription.enabled = payload.enabled
    subscription.management_group_id = payload.management_group_id
    subscription.default_region = payload.default_region
    subscription.tags = payload.tags
    subscription.resource_group_mode = payload.resource_group_mode
    subscription.resource_group_ids = payload.resource_group_ids
    subscription.check_profile_id = payload.check_profile_id
    return await service.upsert_subscription(subscription)
