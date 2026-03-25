from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import get_current_user, get_dashboard_service
from app.api.schemas import InventorySummaryResponse, SummaryResponse, TrendsResponse
from app.application.services.dashboard_service import DashboardService
from app.domain.models import AuthenticatedUser

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard/summary", response_model=SummaryResponse)
async def get_summary(
    user: AuthenticatedUser = Depends(get_current_user),
    service: DashboardService = Depends(get_dashboard_service),
) -> SummaryResponse:
    return SummaryResponse(data=await service.build_summary(user.tenant_id))


@router.get("/dashboard/trends", response_model=TrendsResponse)
async def get_trends(
    days: int = Query(default=30, ge=1, le=365),
    user: AuthenticatedUser = Depends(get_current_user),
    service: DashboardService = Depends(get_dashboard_service),
) -> TrendsResponse:
    return TrendsResponse(items=await service.build_trends(user.tenant_id, days))


@router.get("/dashboard/inventory-summary", response_model=InventorySummaryResponse)
async def get_inventory_summary(
    user: AuthenticatedUser = Depends(get_current_user),
    service: DashboardService = Depends(get_dashboard_service),
) -> InventorySummaryResponse:
    return InventorySummaryResponse(data=await service.build_inventory_summary(user.tenant_id))
