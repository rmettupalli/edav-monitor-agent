from __future__ import annotations

from fastapi import APIRouter, Depends, Path, Query

from app.api.dependencies import get_finding_service, require_roles
from app.api.schemas import EventListResponse, FindingsQueryResponse
from app.application.services.finding_service import FindingService
from app.domain.enums import AppRole
from app.domain.models import AuthenticatedUser, Finding

router = APIRouter(tags=["findings"])


@router.get("/findings", response_model=FindingsQueryResponse)
async def list_findings(
    status: list[str] | None = Query(default=None),
    severity: list[str] | None = Query(default=None),
    check_code: str | None = Query(default=None),
    subscription_id: str | None = Query(default=None),
    resource_group_name: str | None = Query(default=None),
    user: AuthenticatedUser = Depends(require_roles(AppRole.READER)),
    service: FindingService = Depends(get_finding_service),
) -> FindingsQueryResponse:
    items = await service.list_findings(
        user.tenant_id,
        status=status,
        severity=severity,
        check_code=check_code,
        subscription_id=subscription_id,
        resource_group_name=resource_group_name,
    )
    return FindingsQueryResponse(items=items, count=len(items))


@router.get("/findings/{finding_id}", response_model=Finding)
async def get_finding(
    finding_id: str = Path(..., min_length=1),
    user: AuthenticatedUser = Depends(require_roles(AppRole.READER)),
    service: FindingService = Depends(get_finding_service),
) -> Finding:
    return await service.get_finding(user.tenant_id, finding_id)


@router.get("/findings/{finding_id}/events", response_model=EventListResponse)
async def list_finding_events(
    finding_id: str = Path(..., min_length=1),
    user: AuthenticatedUser = Depends(require_roles(AppRole.READER)),
    service: FindingService = Depends(get_finding_service),
) -> EventListResponse:
    finding = await service.get_finding(user.tenant_id, finding_id)
    return EventListResponse(items=await service.list_events(user.tenant_id, finding.finding_key))
