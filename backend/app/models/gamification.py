"""Gamification state: user stats, immutable XP/heart ledgers, daily activity."""

from __future__ import annotations

import datetime as dt
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    Integer,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.types import UtcDateTime

if TYPE_CHECKING:
    from app.models.attempts import ExerciseAttempt, LessonAttempt
    from app.models.user import User


class UserStats(Base):
    """Read-optimized single row per user for XP, streak, hearts, gems.

    ``version`` is an optimistic-lock column; concurrent updates that conflict
    are detected at flush time rather than silently overwriting each other.
    """

    __tablename__ = "user_stats"
    __table_args__ = (
        CheckConstraint(
            "xp >= 0 AND current_streak >= 0 AND longest_streak >= 0", name="non_negative_xp_streak"
        ),
        CheckConstraint(
            "hearts >= 0 AND gems >= 0 AND daily_goal > 0", name="non_negative_hearts_gems"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True, nullable=False
    )
    xp: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    current_streak: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    longest_streak: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_activity_date: Mapped[dt.date | None] = mapped_column(Date, nullable=True)
    hearts: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    hearts_updated_at: Mapped[dt.datetime] = mapped_column(
        UtcDateTime, server_default=func.now(), nullable=False
    )
    gems: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    daily_goal: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # SQLAlchemy appends ``WHERE version = ?`` to every UPDATE of this row and
    # raises StaleDataError when two writers race, so optimistic concurrency
    # is enforced rather than merely declared.
    __mapper_args__ = {"version_id_col": version}

    user: Mapped[User] = relationship(back_populates="stats")


class XpEvent(Base):
    """Immutable XP ledger.

    ``lesson_attempt_id`` is unique, so retrying a lesson completion can never
    award XP twice for the same attempt.
    """

    __tablename__ = "xp_events"
    __table_args__ = (CheckConstraint("amount > 0", name="amount_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    lesson_attempt_id: Mapped[int | None] = mapped_column(
        ForeignKey("lesson_attempts.id", ondelete="SET NULL"), unique=True, nullable=True
    )
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    reason: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(
        UtcDateTime, server_default=func.now(), nullable=False
    )

    user: Mapped[User] = relationship()
    lesson_attempt: Mapped[LessonAttempt | None] = relationship()


class DailyActivity(Base):
    """Per-user, per-local-date activity totals used by streaks and goals."""

    __tablename__ = "daily_activity"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, nullable=False
    )
    activity_date: Mapped[dt.date] = mapped_column(Date, primary_key=True, nullable=False)
    xp: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    completed_lessons: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    goal_met: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    user: Mapped[User] = relationship()


class HeartEvent(Base):
    """Immutable heart delta ledger.

    ``exercise_attempt_id`` is unique so a wrong answer can never decrement
    hearts twice, and refills are recorded with their reason.
    """

    __tablename__ = "heart_events"
    __table_args__ = (CheckConstraint("delta != 0", name="delta_nonzero"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    exercise_attempt_id: Mapped[int | None] = mapped_column(
        ForeignKey("exercise_attempts.id", ondelete="SET NULL"), unique=True, nullable=True
    )
    delta: Mapped[int] = mapped_column(Integer, nullable=False)
    reason: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(
        UtcDateTime, server_default=func.now(), nullable=False
    )

    user: Mapped[User] = relationship()
    exercise_attempt: Mapped[ExerciseAttempt | None] = relationship(back_populates="heart_event")
