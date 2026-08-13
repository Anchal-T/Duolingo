"""Heart management endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import Services, get_current_user, get_services
from app.core.config import settings
from app.models.user import User
from app.schemas.gamification import HeartRefillResponse

router = APIRouter(prefix="/hearts", tags=["hearts"])


@router.post("/refill", response_model=HeartRefillResponse)
def refill_hearts(
    user: User = Depends(get_current_user),
    services: Services = Depends(get_services),
) -> HeartRefillResponse:
    hearts, _ = services.gamification.refill_hearts(user.id, reason="practice")
    return HeartRefillResponse(hearts=hearts, hearts_max=settings.max_hearts)
