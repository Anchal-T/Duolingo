"""Lesson attempts and persisted lesson progress."""

from __future__ import annotations

import datetime as dt
import enum
from typing import TYPE_CHECKING

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Enum,
    ForeignKey,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.types import UtcDateTime

if TYPE_CHECKING:
    from app.models.content import Exercise, Lesson
    from app.models.gamification import HeartEvent
    from app.models.user import User


class AttemptStatus(enum.StrEnum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class AttemptMode(enum.StrEnum):
    STANDARD = "standard"
    LEGENDARY = "legendary"


class FailureReason(enum.StrEnum):
    TIME_EXPIRED = "time_expired"
    OUT_OF_LIVES = "out_of_lives"


class LessonAttempt(Base):
    """One run of a lesson by a user.

    ``client_request_id`` (a client-supplied UUID) makes start idempotent:
    retrying the same start returns the existing attempt instead of creating
    duplicates.
    """

    __tablename__ = "lesson_attempts"
    __table_args__ = (
        UniqueConstraint("client_request_id", name="uq_lesson_attempts_client_request_id"),
        CheckConstraint(
            "starting_hearts >= 0 AND hearts_lost >= 0 AND score >= 0 AND xp_awarded >= 0",
            name="non_negative_counts",
        ),
        CheckConstraint(
            "challenge_lives_starting >= 0 AND challenge_lives_lost >= 0",
            name="non_negative_challenge_lives",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    lesson_id: Mapped[int] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"), index=True, nullable=False
    )
    client_request_id: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[AttemptStatus] = mapped_column(
        Enum(AttemptStatus, native_enum=False, length=16),
        default=AttemptStatus.IN_PROGRESS,
        nullable=False,
        index=True,
    )
    mode: Mapped[AttemptMode] = mapped_column(
        Enum(AttemptMode, native_enum=False, length=16),
        default=AttemptMode.STANDARD,
        nullable=False,
        index=True,
    )
    current_position: Mapped[int] = mapped_column(default=1, nullable=False)
    starting_hearts: Mapped[int] = mapped_column(nullable=False)
    hearts_lost: Mapped[int] = mapped_column(default=0, nullable=False)
    challenge_lives_starting: Mapped[int] = mapped_column(default=0, nullable=False)
    challenge_lives_lost: Mapped[int] = mapped_column(default=0, nullable=False)
    score: Mapped[int] = mapped_column(default=0, nullable=False)
    xp_awarded: Mapped[int] = mapped_column(default=0, nullable=False)
    deadline_at: Mapped[dt.datetime | None] = mapped_column(UtcDateTime, nullable=True)
    failure_reason: Mapped[str | None] = mapped_column(String(32), nullable=True)
    started_at: Mapped[dt.datetime] = mapped_column(
        UtcDateTime, server_default=func.now(), nullable=False
    )
    completed_at: Mapped[dt.datetime | None] = mapped_column(UtcDateTime, nullable=True)

    user: Mapped[User] = relationship()
    lesson: Mapped[Lesson] = relationship()
    exercise_attempts: Mapped[list[ExerciseAttempt]] = relationship(back_populates="lesson_attempt")


class ExerciseAttempt(Base):
    """A single scored answer.

    The unique (lesson_attempt_id, exercise_id) constraint prevents a given
    exercise from being scored twice within one attempt. Only this table holds
    raw submitted answers, whose shape legitimately varies by exercise type.
    """

    __tablename__ = "exercise_attempts"
    __table_args__ = (
        UniqueConstraint(
            "lesson_attempt_id", "exercise_id", name="uq_exercise_attempts_attempt_exercise"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    lesson_attempt_id: Mapped[int] = mapped_column(
        ForeignKey("lesson_attempts.id", ondelete="CASCADE"), index=True, nullable=False
    )
    exercise_id: Mapped[int] = mapped_column(
        ForeignKey("exercises.id", ondelete="CASCADE"), index=True, nullable=False
    )
    submitted_answer: Mapped[dict[str, object]] = mapped_column(JSON, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    answered_at: Mapped[dt.datetime] = mapped_column(
        UtcDateTime, server_default=func.now(), nullable=False
    )

    lesson_attempt: Mapped[LessonAttempt] = relationship(back_populates="exercise_attempts")
    exercise: Mapped[Exercise] = relationship()
    heart_event: Mapped[HeartEvent] = relationship(back_populates="exercise_attempt")


class LessonProgress(Base):
    """Persisted per-user, per-lesson completion record.

    Skill crowns and path completion are derived from these rows, so there is
    no conflicting duplicate counter elsewhere.
    """

    __tablename__ = "lesson_progress"
    __table_args__ = (
        CheckConstraint("best_score >= 0 AND completion_count >= 0", name="non_negative_counts"),
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, nullable=False
    )
    lesson_id: Mapped[int] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"), primary_key=True, nullable=False
    )
    first_completed_at: Mapped[dt.datetime] = mapped_column(
        UtcDateTime, server_default=func.now(), nullable=False
    )
    last_completed_at: Mapped[dt.datetime] = mapped_column(
        UtcDateTime, server_default=func.now(), nullable=False
    )
    best_score: Mapped[int] = mapped_column(default=0, nullable=False)
    completion_count: Mapped[int] = mapped_column(default=1, nullable=False)
    legendary_completed_at: Mapped[dt.datetime | None] = mapped_column(UtcDateTime, nullable=True)
    legendary_best_score: Mapped[int] = mapped_column(default=0, nullable=False)

    user: Mapped[User] = relationship()
    lesson: Mapped[Lesson] = relationship()
