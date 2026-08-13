"""Profile read model."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.clock import Clock
from app.core.errors import ConflictError
from app.models.attempts import LessonProgress
from app.models.gamification import DailyActivity, UserStats
from app.models.user import User
from app.schemas.auth import UserPublic
from app.schemas.gamification import ProfileResponse, TopStats
from app.services.gamification_service import get_user_stats, user_zone


class ProfileQuery:
    def __init__(self, session: Session, clock: Clock) -> None:
        self._session = session
        self._clock = clock

    def get_profile(self, user: User, hearts: int, hearts_max: int) -> ProfileResponse:
        stats = get_user_stats(self._session, user.id)
        if stats is None:
            raise ConflictError("User stats missing")

        total_lessons = self._session.scalar(
            select(func.count())
            .select_from(LessonProgress)
            .where(LessonProgress.user_id == user.id)
        )
        today = self._clock.now().astimezone(user_zone(user)).date()
        activity = self._session.get(DailyActivity, (user.id, today))
        daily_xp = activity.xp if activity is not None else 0
        goal_met = activity.goal_met if activity is not None else False

        return ProfileResponse(
            user=UserPublic.model_validate(user),
            stats=TopStats(
                streak=stats.current_streak,
                total_xp=stats.xp,
                hearts=hearts,
                hearts_max=hearts_max,
                gems=stats.gems,
                daily_goal=stats.daily_goal,
                daily_xp=daily_xp,
                daily_goal_met=goal_met,
            ),
            total_lessons_completed=int(total_lessons or 0),
            achievements=self._achievements(stats),
        )

    @staticmethod
    def _achievements(stats: UserStats) -> list[str]:
        earned: list[str] = []
        if stats.xp >= 10:
            earned.append("first_steps")
        if stats.xp >= 100:
            earned.append("xp_hundred")
        if stats.current_streak >= 3:
            earned.append("streak_three")
        if stats.current_streak >= 7:
            earned.append("streak_seven")
        return earned
