"""Gamification transactions: hearts, XP, streaks, and daily activity.

All mutating methods assume the caller holds an open session whose commit is
controlled by the HTTP layer, so lesson completion becomes one atomic
transaction: attempt status, lesson progress upsert, XP ledger insert, stat
update, daily activity, and streak rules either all apply or none do.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.clock import Clock
from app.core.config import settings
from app.core.errors import ConflictError
from app.models.attempts import AttemptMode, AttemptStatus, LessonAttempt, LessonProgress
from app.models.gamification import DailyActivity, HeartEvent, UserStats, XpEvent
from app.models.user import User
from app.schemas.gamification import AchievementBadge

_DEFAULT_TZ = ZoneInfo("UTC")


def user_zone(user: User) -> ZoneInfo:
    """IANA timezone for a user, falling back to UTC on invalid values."""
    try:
        return ZoneInfo(user.timezone)
    except Exception:  # noqa: BLE001 - invalid stored timezone should not break the app
        return _DEFAULT_TZ


def get_user_stats(session: Session, user_id: int) -> UserStats | None:
    """Fetch a user's stats row by ``user_id``.

    ``UserStats`` has its own surrogate primary key, so ``session.get`` by
    user id would be wrong; always resolve through the unique ``user_id``
    column.
    """
    return session.scalar(select(UserStats).where(UserStats.user_id == user_id))


@dataclass(frozen=True)
class CompletionAward:
    xp_awarded: int
    score: int
    total_xp: int
    current_streak: int
    hearts_left: int
    new_achievements: tuple[AchievementBadge, ...] = ()


class GamificationService:
    def __init__(self, session: Session, clock: Clock) -> None:
        self._session = session
        self._clock = clock

    # -- hearts -------------------------------------------------------------

    def effective_hearts(self, user_id: int) -> tuple[int, dt.datetime | None]:
        """Return (hearts, next_refill_at) with lazy regeneration applied.

        Read-only: regeneration is materialized only when a subsequent write
        needs an accurate balance, avoiding writes on every page load.
        """
        stats = self._get_stats(user_id)
        if stats is None:
            return 0, None
        if stats.hearts >= settings.max_hearts:
            return stats.hearts, None

        now = self._clock.now()
        elapsed_minutes = max(0, (now - stats.hearts_updated_at).total_seconds() / 60)
        regen = int(elapsed_minutes // settings.heart_regen_minutes)
        hearts = min(settings.max_hearts, stats.hearts + regen)
        if hearts >= settings.max_hearts:
            return hearts, None
        next_refill = stats.hearts_updated_at + dt.timedelta(
            minutes=settings.heart_regen_minutes * (regen + 1)
        )
        return hearts, next_refill

    def _materialize_regen(self, stats: UserStats) -> None:
        """Apply lazy heart regeneration to the stats row before a mutation."""
        hearts, _ = self.effective_hearts(stats.user_id)
        if hearts != stats.hearts:
            stats.hearts = hearts
            stats.hearts_updated_at = self._clock.now()

    def apply_wrong_answer(self, user_id: int, exercise_attempt_id: int) -> int:
        """Record one heart loss, returning the new balance."""
        stats = self._get_stats(user_id)
        if stats is None:
            raise ConflictError("User stats missing")
        self._materialize_regen(stats)
        stats.hearts = max(0, stats.hearts - 1)
        stats.hearts_updated_at = self._clock.now()
        self._session.add(
            HeartEvent(
                user_id=user_id,
                exercise_attempt_id=exercise_attempt_id,
                delta=-1,
                reason="wrong_answer",
            )
        )
        self._session.flush()
        return stats.hearts

    def refill_hearts(self, user_id: int, reason: str) -> tuple[int, dt.datetime | None]:
        """Refill hearts to max and record a ledger event (e.g. practice)."""
        stats = self._get_stats(user_id)
        if stats is None:
            raise ConflictError("User stats missing")
        self._materialize_regen(stats)
        if stats.hearts >= settings.max_hearts:
            return stats.hearts, None
        delta = settings.max_hearts - stats.hearts
        stats.hearts = settings.max_hearts
        stats.hearts_updated_at = self._clock.now()
        self._session.add(
            HeartEvent(user_id=user_id, exercise_attempt_id=None, delta=delta, reason=reason)
        )
        self._session.flush()
        return stats.hearts, None

    # -- lesson completion --------------------------------------------------

    def award_lesson_completion(self, user_id: int, attempt: LessonAttempt) -> CompletionAward:
        """Apply the full completion effect in the caller's transaction.

        Safe against double-award: ``xp_events.lesson_attempt_id`` is unique
        and the attempt status guard rejects already-completed attempts.
        """
        user = self._session.get(User, user_id)
        stats = self._get_stats(user_id)
        if user is None or stats is None:
            raise ConflictError("User or stats missing")
        if attempt.status is AttemptStatus.COMPLETED:
            raise ConflictError("Attempt already completed")

        self._materialize_regen(stats)
        lesson = attempt.lesson
        legendary = attempt.mode is AttemptMode.LEGENDARY
        amount = settings.legendary_xp if legendary else lesson.xp_reward
        reason = "legendary" if legendary else "lesson"
        now = self._clock.now()
        today = now.astimezone(user_zone(user)).date()

        # 1. Persisted lesson progress (upsert).
        progress = self._session.get(LessonProgress, (user_id, lesson.id))
        if progress is None:
            self._session.add(
                LessonProgress(
                    user_id=user_id,
                    lesson_id=lesson.id,
                    first_completed_at=now,
                    last_completed_at=now,
                    best_score=attempt.score,
                    completion_count=0 if legendary else 1,
                    legendary_completed_at=now if legendary else None,
                    legendary_best_score=attempt.score if legendary else 0,
                )
            )
        else:
            if legendary:
                progress.legendary_completed_at = now
                progress.legendary_best_score = max(progress.legendary_best_score, attempt.score)
            else:
                progress.last_completed_at = now
                progress.best_score = max(progress.best_score, attempt.score)
                progress.completion_count += 1

        # 2. XP ledger + running total.
        self._session.add(
            XpEvent(user_id=user_id, lesson_attempt_id=attempt.id, amount=amount, reason=reason)
        )
        stats.xp += amount

        # 3. Streak rules (same day keeps, yesterday extends, gap resets).
        if stats.last_activity_date is None or stats.last_activity_date < today - dt.timedelta(
            days=1
        ):
            stats.current_streak = 1
        elif stats.last_activity_date == today - dt.timedelta(days=1):
            stats.current_streak += 1
        stats.longest_streak = max(stats.longest_streak, stats.current_streak)
        stats.last_activity_date = today

        # 4. Daily activity + goal indicator.
        activity = self._session.get(DailyActivity, (user_id, today))
        if activity is None:
            activity = DailyActivity(
                user_id=user_id, activity_date=today, xp=0, completed_lessons=0
            )
            self._session.add(activity)
        activity.xp += amount
        if not legendary:
            activity.completed_lessons += 1
        activity.goal_met = activity.xp >= stats.daily_goal

        # 5. Terminal attempt state.
        attempt.status = AttemptStatus.COMPLETED
        attempt.completed_at = now
        attempt.xp_awarded = amount

        self._session.flush()
        from app.services.achievement_service import AchievementService

        new_achievements = AchievementService(self._session, self._clock).check_and_award(
            user_id, attempt
        )
        return CompletionAward(
            xp_awarded=amount,
            score=attempt.score,
            total_xp=stats.xp,
            current_streak=stats.current_streak,
            hearts_left=stats.hearts,
            new_achievements=tuple(new_achievements),
        )

    # -- helpers ------------------------------------------------------------

    def _get_stats(self, user_id: int) -> UserStats | None:
        return get_user_stats(self._session, user_id)
