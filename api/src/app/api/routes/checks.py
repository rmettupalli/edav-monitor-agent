from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.dependencies import get_context_service, require_roles
from app.api.schemas import CheckListResponse
from app.application.services.context_service import ContextService
from app.domain.enums import AppRole
from app.domain.models import AuthenticatedUser

router = APIRouter(tags=["checks"])


@router.get("/checks", response_model=CheckListResponse)
async def list_checks(
    user: AuthenticatedUser = Depends(require_roles(AppRole.READER)),
    service: ContextService = Depends(get_context_service),
) -> CheckListResponse:
    return CheckListResponse(items=await service.list_checks(user.tenant_id))
