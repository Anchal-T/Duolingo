"""Award badges from current stats and the just-completed attempt."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.achievements.catalog import ACHIEVEMENT_CATALOG
from app.core.clock import Clock
from app.models.achievements import Achievement, UserAchievement
from app.models.attempts import LessonAttempt, LessonProgress
from app.models.content import Exercise
from app.models.gamification import UserStats
from app.schemas.gamification import AchievementBadge
from app.services.gamification_service import get_user_stats


class AchievementService:
    def __init__(self, session: Session, clock: Clock) -> None:
        self._session = session
        self._clock = clock

    def catalog_for_user(self, user_id: int) -> list[AchievementBadge]:
        stats = get_user_stats(self._session, user_id)
        progress = self._progress(user_id, stats, attempt=None)
        earned_rows = self._session.scalars(
            select(UserAchievement)
            .where(UserAchievement.user_id == user_id)
            .join(Achievement)
        ).all()
        earned_by_id = {row.achievement_id: row for row in earned_rows}
        badges: list[AchievementBadge] = []
        for definition in ACHIEVEMENT_CATALOG:
            row = self._by_code(definition["code"])
            if row is None:
                continue
            unlock = earned_by_id.get(row.id)
            current = min(progress[definition["code"]], definition["target"])
            badges.append(
                AchievementBadge(
                    code=row.code,
                    title=row.title,
                    description=row.description,
                    icon=row.icon,
                    category=row.category,
                    progress=current,
                    target=row.target,
                    earned=unlock is not None,
                    earned_at=unlock.earned_at if unlock is not None else None,
                )
            )
        return badges

    def check_and_award(
        self, user_id: int, attempt: LessonAttempt | None
    ) -> list[AchievementBadge]:
        """Insert newly earned badges. Safe to call repeatedly."""
        stats = get_user_stats(self._session, user_id)
        progress = self._progress(user_id, stats, attempt)
        now = self._clock.now()
        newly: list[AchievementBadge] = []
        for definition in ACHIEVEMENT_CATALOG:
            if progress[definition["code"]] < definition["target"]:
                continue
            row = self._by_code(definition["code"])
            if row is None:
                continue
            existing = self._session.scalar(
                select(UserAchievement).where(
                    UserAchievement.user_id == user_id,
                    UserAchievement.achievement_id == row.id,
                )
            )
            if existing is not None:
                continue
            unlock = UserAchievement(
                user_id=user_id,
                achievement_id=row.id,
                earned_at=now,
                source_attempt_id=attempt.id if attempt is not None else None,
            )
            self._session.add(unlock)
            newly.append(
                AchievementBadge(
                    code=row.code,
                    title=row.title,
                    description=row.description,
                    icon=row.icon,
                    category=row.category,
                    progress=definition["target"],
                    target=row.target,
                    earned=True,
                    earned_at=now,
                )
            )
        self._session.flush()
        return newly

    def _progress(
        self, user_id: int, stats: UserStats | None, attempt: LessonAttempt | None
    ) -> dict[str, int]:
        lesson_rows = self._session.scalars(
            select(LessonProgress).where(LessonProgress.user_id == user_id)
        ).all()
        distinct_lessons = len(lesson_rows)
        completions = sum(row.completion_count for row in lesson_rows)
        legendary_wins = sum(1 for row in lesson_rows if row.legendary_completed_at is not None)
        xp = stats.xp if stats is not None else 0
        streak = stats.current_streak if stats is not None else 0

        perfect = 0
        if attempt is not None:
            total = self._session.scalar(
                select(func.count())
                .select_from(Exercise)
                .where(Exercise.lesson_id == attempt.lesson_id)
            )
            if int(total or 0) > 0 and attempt.score == int(total or 0):
                perfect = 1
        elif any(True for row in lesson_rows):
            # Profile view: treat the badge as complete only after it has been awarded.
            owned = {
                code
                for code in self._session.scalars(
                    select(Achievement.code)
                    .join(UserAchievement, UserAchievement.achievement_id == Achievement.id)
                    .where(UserAchievement.user_id == user_id)
                ).all()
            }
            if "perfectionist" in owned:
                perfect = 1

        return {
            "first_steps": distinct_lessons,
            "xp_hundred": xp,
            "streak_three": streak,
            "streak_seven": streak,
            "scholar": completions,
            "perfectionist": perfect,
            "legendary": legendary_wins,
        }

    def _by_code(self, code: str) -> Achievement | None:
        return self._session.scalar(select(Achievement).where(Achievement.code == code))
