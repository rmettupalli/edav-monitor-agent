from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_user
from app.api.schemas import CurrentUserResponse
from app.domain.models import AuthenticatedUser

router = APIRouter(tags=["auth"])


@router.get("/auth/me", response_model=CurrentUserResponse)
async def read_me(user: AuthenticatedUser = Depends(get_current_user)) -> CurrentUserResponse:
    return CurrentUserResponse(**user.model_dump())

