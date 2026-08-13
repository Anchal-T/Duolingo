"""Gamification transactions: streak rules, hearts, and completion idempotency."""

from __future__ import annotations

import datetime as dt

import pytest
from app.core.config import settings
from app.core.errors import ConflictError
from app.models.attempts import AttemptStatus, ExerciseAttempt, LessonAttempt, LessonProgress
from app.models.content import Exercise, Lesson
from app.models.gamification import DailyActivity, HeartEvent, UserStats, XpEvent
from app.models.user import User
from app.services.gamification_service import GamificationService, get_user_stats
from sqlalchemy import select

NOW = dt.datetime(2026, 1, 10, 12, 0, tzinfo=dt.UTC)


@pytest.fixture()
def learner(db, fake_clock) -> tuple[User, UserStats]:
    user = User(
        email="gametest@example.com",
        username="gametest",
        display_name="Game Test",
        password_hash="x",
        timezone="UTC",
    )
    db.add(user)
    db.flush()
    stats = UserStats(
        user_id=user.id,
        hearts=5,
        hearts_updated_at=fake_clock.now(),
        daily_goal=settings.daily_goal_xp,
    )
    db.add(stats)
    db.flush()
    return user, stats


@pytest.fixture()
def in_progress_attempt(db, learner: tuple[User, UserStats]) -> LessonAttempt:
    lesson = db.scalar(select(Lesson).order_by(Lesson.id).limit(1))
    assert lesson is not None
    attempt = LessonAttempt(
        user_id=learner[0].id,
        lesson_id=lesson.id,
        client_request_id="gametest-attempt",
        status=AttemptStatus.IN_PROGRESS,
        current_position=99,  # all answered, per the service contract
        starting_hearts=5,
        score=5,
    )
    db.add(attempt)
    db.flush()
    return attempt


@pytest.fixture()
def exercise_attempt(db, in_progress_attempt: LessonAttempt) -> ExerciseAttempt:
    exercise = db.scalar(select(Exercise).order_by(Exercise.id).limit(1))
    assert exercise is not None
    record = ExerciseAttempt(
        lesson_attempt_id=in_progress_attempt.id,
        exercise_id=exercise.id,
        submitted_answer={},
        is_correct=False,
    )
    db.add(record)
    db.flush()
    return record


def _service(db, fake_clock) -> GamificationService:
    return GamificationService(db, fake_clock)


# -- streak rules ------------------------------------------------------------


def test_first_activity_sets_streak_to_one(db, learner, fake_clock, in_progress_attempt) -> None:
    service = _service(db, fake_clock)
    result = service.award_lesson_completion(learner[0].id, in_progress_attempt)
    assert result.current_streak == 1
    assert learner[1].current_streak == 1
    assert learner[1].last_activity_date == NOW.date()


def test_same_day_activity_keeps_streak(db, learner, fake_clock, in_progress_attempt) -> None:
    learner[1].last_activity_date = NOW.date()
    learner[1].current_streak = 5
    result = _service(db, fake_clock).award_lesson_completion(learner[0].id, in_progress_attempt)
    assert result.current_streak == 5


def test_consecutive_day_extends_streak(db, learner, fake_clock, in_progress_attempt) -> None:
    learner[1].last_activity_date = NOW.date() - dt.timedelta(days=1)
    learner[1].current_streak = 5
    result = _service(db, fake_clock).award_lesson_completion(learner[0].id, in_progress_attempt)
    assert result.current_streak == 6
    assert learner[1].longest_streak == 6


def test_missed_day_resets_streak(db, learner, fake_clock, in_progress_attempt) -> None:
    learner[1].last_activity_date = NOW.date() - dt.timedelta(days=3)
    learner[1].current_streak = 9
    result = _service(db, fake_clock).award_lesson_completion(learner[0].id, in_progress_attempt)
    assert result.current_streak == 1


def test_timezone_boundary_uses_local_date(db, learner, fake_clock, in_progress_attempt) -> None:
    # Learner is in UTC+14; 23:00 UTC on Jan 10 is Jan 11 locally.
    learner[0].timezone = "Pacific/Kiritimati"
    fake_clock.set_now(dt.datetime(2026, 1, 10, 23, 0, tzinfo=dt.UTC))
    learner[1].last_activity_date = dt.date(2026, 1, 10)  # yesterday locally
    learner[1].current_streak = 2
    result = _service(db, fake_clock).award_lesson_completion(learner[0].id, in_progress_attempt)
    assert result.current_streak == 3
    activity = db.get(DailyActivity, (learner[0].id, dt.date(2026, 1, 11)))
    assert activity is not None


# -- completion effects ------------------------------------------------------


def test_completion_is_one_atomic_award(db, learner, fake_clock, in_progress_attempt) -> None:
    service = _service(db, fake_clock)
    result = service.award_lesson_completion(learner[0].id, in_progress_attempt)

    assert result.xp_awarded == 10
    assert learner[1].xp == 10
    assert in_progress_attempt.status is AttemptStatus.COMPLETED
    assert in_progress_attempt.xp_awarded == 10

    progress = db.get(LessonProgress, (learner[0].id, in_progress_attempt.lesson_id))
    assert progress is not None and progress.completion_count == 1
    assert (
        db.scalar(select(XpEvent).where(XpEvent.lesson_attempt_id == in_progress_attempt.id))
        is not None
    )
    activity = db.get(DailyActivity, (learner[0].id, NOW.date()))
    assert activity is not None and activity.completed_lessons == 1 and activity.goal_met is True

    # Re-awarding the same attempt must fail (unique XP event + status guard).
    with pytest.raises(ConflictError):
        service.award_lesson_completion(learner[0].id, in_progress_attempt)


def test_second_completion_of_same_lesson_increments_count(db, learner, fake_clock) -> None:
    lesson = db.scalar(select(Lesson).order_by(Lesson.id).limit(1))
    assert lesson is not None
    service = _service(db, fake_clock)
    for index in range(2):
        attempt = LessonAttempt(
            user_id=learner[0].id,
            lesson_id=lesson.id,
            client_request_id=f"attempt-{index}",
            status=AttemptStatus.IN_PROGRESS,
            current_position=99,
            starting_hearts=5,
            score=5,
        )
        db.add(attempt)
        db.flush()
        service.award_lesson_completion(learner[0].id, attempt)
    progress = db.get(LessonProgress, (learner[0].id, lesson.id))
    assert progress is not None and progress.completion_count == 2
    assert learner[1].xp == 20


# -- hearts ------------------------------------------------------------------


def test_effective_hearts_regenerates_lazily(db, learner, fake_clock) -> None:
    learner[1].hearts = 2
    learner[1].hearts_updated_at = fake_clock.now() - dt.timedelta(
        minutes=settings.heart_regen_minutes * 2
    )
    service = _service(db, fake_clock)
    hearts, next_refill = service.effective_hearts(learner[0].id)
    assert hearts == 4
    assert next_refill is not None and next_refill > fake_clock.now()


def test_effective_hearts_caps_at_max(db, learner, fake_clock) -> None:
    learner[1].hearts = 4
    learner[1].hearts_updated_at = fake_clock.now() - dt.timedelta(hours=10)
    hearts, next_refill = _service(db, fake_clock).effective_hearts(learner[0].id)
    assert hearts == settings.max_hearts
    assert next_refill is None


def test_wrong_answer_loses_one_heart(db, learner, fake_clock, exercise_attempt) -> None:
    service = _service(db, fake_clock)
    new_hearts = service.apply_wrong_answer(learner[0].id, exercise_attempt_id=exercise_attempt.id)
    assert new_hearts == 4
    assert learner[1].hearts == 4
    event = db.scalar(
        select(HeartEvent).where(HeartEvent.exercise_attempt_id == exercise_attempt.id)
    )
    assert event is not None and event.delta == -1


def test_refill_records_event_and_caps(db, learner, fake_clock) -> None:
    learner[1].hearts = 1
    service = _service(db, fake_clock)
    hearts, _ = service.refill_hearts(learner[0].id, reason="practice")
    assert hearts == settings.max_hearts
    event = db.scalar(select(HeartEvent).where(HeartEvent.reason == "practice"))
    assert event is not None and event.delta == settings.max_hearts - 1


def test_stats_are_resolved_by_user_id_not_primary_key(db, fake_clock) -> None:
    """Regression: UserStats has its own PK, so lookups must use user_id."""
    user = User(
        email="stats-key@example.com",
        username="statskey",
        display_name="Stats Key",
        password_hash="x",
    )
    db.add(user)
    db.flush()
    stats = UserStats(
        id=user.id + 1000,  # deliberately different from the user id
        user_id=user.id,
        hearts=5,
        hearts_updated_at=fake_clock.now(),
        daily_goal=10,
    )
    db.add(stats)
    db.flush()

    service = _service(db, fake_clock)
    hearts, _ = service.effective_hearts(user.id)
    assert hearts == 5
    assert get_user_stats(db, user.id) is stats
