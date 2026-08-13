"""Profile and daily-goal endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import Services, get_current_user, get_services
from app.core.config import settings
from app.core.errors import ConflictError
from app.models.user import User
from app.schemas.gamification import DailyGoalUpdate, ProfileResponse, TopStats
from app.services.gamification_service import get_user_stats

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_model=ProfileResponse)
def get_profile(
    user: User = Depends(get_current_user),
    services: Services = Depends(get_services),
) -> ProfileResponse:
    hearts, _ = services.gamification.effective_hearts(user.id)
    return services.profile.get_profile(user, hearts, settings.max_hearts)


@router.patch("/daily-goal", response_model=TopStats)
def update_daily_goal(
    payload: DailyGoalUpdate,
    user: User = Depends(get_current_user),
    services: Services = Depends(get_services),
) -> TopStats:
    stats = get_user_stats(services.session, user.id)
    if stats is None:
        raise ConflictError("User stats missing")
    stats.daily_goal = payload.daily_goal
    hearts, _ = services.gamification.effective_hearts(user.id)
    profile = services.profile.get_profile(user, hearts, settings.max_hearts)
    return profile.stats
