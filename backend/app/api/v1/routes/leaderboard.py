"""Leaderboard endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import Services, get_current_user, get_services
from app.models.user import User
from app.schemas.gamification import LeaderboardResponse

router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])


@router.get("", response_model=LeaderboardResponse)
def get_leaderboard(
    user: User = Depends(get_current_user),
    services: Services = Depends(get_services),
) -> LeaderboardResponse:
    return services.leaderboard.get_leaderboard(user.id)
