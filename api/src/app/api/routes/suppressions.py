from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_context_service, require_roles
from app.api.schemas import SuppressionListResponse, SuppressionUpsertRequest
from app.application.services.context_service import ContextService
from app.domain.enums import AppRole
from app.domain.models import AuthenticatedUser, SuppressionRule

router = APIRouter(tags=["suppressions"])


@router.get("/suppressions", response_model=SuppressionListResponse)
async def list_suppressions(
    user: AuthenticatedUser = Depends(require_roles(AppRole.READER)),
    service: ContextService = Depends(get_context_service),
) -> SuppressionListResponse:
    return SuppressionListResponse(items=await service.list_suppressions(user.tenant_id, active_only=False))


@router.post("/suppressions", response_model=SuppressionRule, status_code=status.HTTP_201_CREATED)
async def upsert_suppression(
    payload: SuppressionUpsertRequest,
    user: AuthenticatedUser = Depends(require_roles(AppRole.ADMIN, AppRole.OPERATOR)),
    service: ContextService = Depends(get_context_service),
) -> SuppressionRule:
    rule = SuppressionRule(
        tenant_id=user.tenant_id,
        rule_type=payload.rule_type,
        scope_type=payload.scope_type,
        check_code=payload.check_code,
        reason=payload.reason,
        subscription_id=payload.subscription_id,
        resource_group_name=payload.resource_group_name,
        resource_id=payload.resource_id,
        resource_type=payload.resource_type,
        created_by=payload.created_by,
        expires_at=payload.expires_at,
    )
    return await service.upsert_suppression(rule)
