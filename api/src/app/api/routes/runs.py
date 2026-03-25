from __future__ import annotations

from fastapi import APIRouter, Depends, Path

from app.api.dependencies import get_run_service, require_roles
from app.api.schemas import RunTriggerRequest, RunsQueryResponse
from app.application.services.run_service import RunService
from app.domain.enums import AppRole
from app.domain.models import AuthenticatedUser, MonitorRun

router = APIRouter(tags=["runs"])


@router.get("/runs", response_model=RunsQueryResponse)
async def list_runs(
    user: AuthenticatedUser = Depends(require_roles(AppRole.READER)),
    service: RunService = Depends(get_run_service),
) -> RunsQueryResponse:
    items = await service.list_runs(user.tenant_id)
    return RunsQueryResponse(items=items, count=len(items))


@router.get("/runs/{run_id}", response_model=MonitorRun)
async def get_run(
    run_id: str = Path(..., min_length=1),
    user: AuthenticatedUser = Depends(require_roles(AppRole.READER)),
    service: RunService = Depends(get_run_service),
) -> MonitorRun:
    return await service.get_run(user.tenant_id, run_id)


@router.post("/runs", response_model=MonitorRun)
async def trigger_run(
    payload: RunTriggerRequest,
    user: AuthenticatedUser = Depends(require_roles(AppRole.OPERATOR, AppRole.ADMIN)),
    service: RunService = Depends(get_run_service),
) -> MonitorRun:
    return await service.trigger_run(
        user.tenant_id,
        triggered_by=user.display_name or user.subject,
        trigger_type=payload.trigger_type,
    )

