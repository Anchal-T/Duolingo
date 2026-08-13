"""Idempotent database seeder.

Creates the Spanish course tree plus the primary demo learner and leaderboard
users. Safe to run on every startup: course creation exits early once the
course exists, then additive bonus data (achievements, speech, weekly XP) is
reconciled.
"""

from __future__ import annotations

import datetime as dt
from typing import Any, TypedDict

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.achievements.catalog import ACHIEVEMENT_CATALOG
from app.core.clock import SystemClock
from app.core.config import settings
from app.core.league import week_bounds
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.achievements import Achievement
from app.models.attempts import LessonProgress
from app.models.content import (
    AcceptedAnswer,
    Course,
    Exercise,
    ExerciseOption,
    ExerciseType,
    Lesson,
    MatchPair,
    Skill,
    SkillPrerequisite,
    Unit,
    WordBankToken,
)
from app.models.gamification import DailyActivity, UserStats, XpEvent
from app.models.user import CourseEnrollment, User
from app.seed.seed_data import COURSE
from app.services.achievement_service import AchievementService

EXERCISE_TYPE_BY_NAME = {exercise_type.value: exercise_type for exercise_type in ExerciseType}

DEMO_EMAIL = "demo@duolingo.app"
DEMO_USERNAME = "demo"
DEMO_DISPLAY_NAME = "Demo Learner"


class LeaderboardSeed(TypedDict):
    username: str
    display_name: str
    xp: int
    streak: int


LEADERBOARD_USERS: list[LeaderboardSeed] = [
    {"username": "polyglot_pia", "display_name": "Pia", "xp": 120, "streak": 12},
    {"username": "verb_victor", "display_name": "Victor", "xp": 90, "streak": 8},
    {"username": "grammar_grace", "display_name": "Grace", "xp": 60, "streak": 5},
    {"username": "bonus_bob", "display_name": "Bob", "xp": 45, "streak": 2},
]


def run_seed() -> None:
    with SessionLocal() as session:
        course = session.scalar(select(Course).where(Course.slug == COURSE["slug"]))
        if course is None:
            course = _create_course_tree(session)
            session.flush()
            _create_demo_user(session, course)
            _create_leaderboard_users(session)
        _ensure_speech(session)
        _ensure_achievements(session)
        _ensure_weekly_xp(session)
        _ensure_demo_awards(session)
        session.commit()


def _create_course_tree(session: Session) -> Course:
    course = Course(
        slug=COURSE["slug"],
        title=COURSE["title"],
        source_language=COURSE["source_language"],
        target_language=COURSE["target_language"],
        is_published=True,
    )
    session.add(course)
    session.flush()

    previous_skill: Skill | None = None
    for unit_index, unit_data in enumerate(COURSE["units"], start=1):
        unit = Unit(
            course_id=course.id,
            title=unit_data["title"],
            description=unit_data.get("description"),
            position=unit_index,
        )
        session.add(unit)
        session.flush()
        for skill_index, skill_data in enumerate(unit_data["skills"], start=1):
            skill = Skill(
                unit_id=unit.id,
                slug=skill_data["slug"],
                title=skill_data["title"],
                icon=skill_data["icon"],
                position=skill_index,
            )
            session.add(skill)
            session.flush()
            if previous_skill is not None:
                session.add(
                    SkillPrerequisite(skill_id=skill.id, prerequisite_skill_id=previous_skill.id)
                )
            previous_skill = skill
            _create_lessons(session, skill, skill_data["lessons"])
    return course


def _create_lessons(session: Session, skill: Skill, lessons: list[dict[str, Any]]) -> None:
    for lesson_index, lesson_data in enumerate(lessons, start=1):
        lesson = Lesson(
            skill_id=skill.id, title=lesson_data["title"], position=lesson_index, xp_reward=10
        )
        session.add(lesson)
        session.flush()
        for exercise_index, exercise_data in enumerate(lesson_data["exercises"], start=1):
            _create_exercise(session, lesson, exercise_data, exercise_index)


def _create_exercise(session: Session, lesson: Lesson, data: dict[str, Any], position: int) -> None:
    exercise = Exercise(
        lesson_id=lesson.id,
        type=EXERCISE_TYPE_BY_NAME[data["type"]],
        prompt=data["prompt"],
        instruction=data.get("instruction"),
        explanation=data.get("explanation"),
        speech_text=data["prompt"],
        speech_locale="en-US",
        position=position,
    )
    session.add(exercise)
    session.flush()

    for option_index, option in enumerate(data.get("options", []), start=1):
        session.add(
            ExerciseOption(
                exercise_id=exercise.id,
                text=option["text"],
                is_correct=option["is_correct"],
                position=option_index,
            )
        )
    for token_index, token in enumerate(data.get("word_bank", []), start=1):
        session.add(
            WordBankToken(
                exercise_id=exercise.id,
                text=token["text"],
                is_distractor=token["is_distractor"],
                position=token_index,
            )
        )
    for pair_index, pair in enumerate(data.get("pairs", []), start=1):
        session.add(
            MatchPair(
                exercise_id=exercise.id,
                left_value=pair["left"],
                right_value=pair["right"],
                position=pair_index,
            )
        )
    for accepted in data.get("accepted", []):
        session.add(
            AcceptedAnswer(
                exercise_id=exercise.id, normalized_text=_normalize_for_storage(accepted)
            )
        )


def _normalize_for_storage(text: str) -> str:
    """Mirror of evaluator normalization; see services.answer_evaluators."""
    from app.services.answer_evaluators import normalize_text

    return normalize_text(text)


def _create_demo_user(session: Session, course: Course) -> None:
    password = settings.seed_credentials_password
    user = User(
        email=DEMO_EMAIL,
        username=DEMO_USERNAME,
        display_name=DEMO_DISPLAY_NAME,
        password_hash=hash_password(password),
        timezone="UTC",
    )
    session.add(user)
    session.flush()
    session.add(CourseEnrollment(user_id=user.id, course_id=course.id))

    now = dt.datetime.now(dt.UTC)
    yesterday = now.date() - dt.timedelta(days=1)
    session.add(
        UserStats(
            user_id=user.id,
            xp=30,
            current_streak=3,
            longest_streak=3,
            last_activity_date=yesterday,
            hearts=settings.max_hearts,
            hearts_updated_at=now,
            daily_goal=settings.daily_goal_xp,
        )
    )

    lessons = session.scalars(
        select(Lesson)
        .join(Skill, Lesson.skill_id == Skill.id)
        .join(Unit, Skill.unit_id == Unit.id)
        .order_by(Unit.position, Skill.position, Lesson.position)
    ).all()
    for lesson in lessons[:3]:
        exercise_count = session.scalar(
            select(func.count()).select_from(Exercise).where(Exercise.lesson_id == lesson.id)
        )
        session.add(
            LessonProgress(
                user_id=user.id,
                lesson_id=lesson.id,
                first_completed_at=now - dt.timedelta(days=2),
                last_completed_at=now - dt.timedelta(days=1),
                best_score=int(exercise_count or 0),
                completion_count=1,
            )
        )
        session.add(XpEvent(user_id=user.id, lesson_attempt_id=None, amount=10, reason="lesson"))
    session.add(
        DailyActivity(
            user_id=user.id,
            activity_date=yesterday,
            xp=30,
            completed_lessons=3,
            goal_met=True,
        )
    )


def _create_leaderboard_users(session: Session) -> None:
    password = settings.seed_credentials_password
    for index, entry in enumerate(LEADERBOARD_USERS):
        user = User(
            email=f"{entry['username']}@duolingo.app",
            username=entry["username"],
            display_name=entry["display_name"],
            password_hash=hash_password(password),
            timezone="UTC",
        )
        session.add(user)
        session.flush()
        session.add(
            UserStats(
                user_id=user.id,
                xp=entry["xp"],
                current_streak=entry["streak"],
                longest_streak=entry["streak"],
                last_activity_date=dt.date.today() - dt.timedelta(days=index),
                hearts=settings.max_hearts,
                daily_goal=settings.daily_goal_xp,
            )
        )


def _ensure_speech(session: Session) -> None:
    exercises = session.scalars(select(Exercise).where(Exercise.speech_text.is_(None))).all()
    for exercise in exercises:
        exercise.speech_text = exercise.prompt
        exercise.speech_locale = "en-US"


def _ensure_achievements(session: Session) -> None:
    for definition in ACHIEVEMENT_CATALOG:
        existing = session.scalar(select(Achievement).where(Achievement.code == definition["code"]))
        if existing is None:
            session.add(Achievement(**definition))
            continue
        existing.title = definition["title"]
        existing.description = definition["description"]
        existing.icon = definition["icon"]
        existing.category = definition["category"]
        existing.target = definition["target"]
        existing.sort_order = definition["sort_order"]
    session.flush()


def _ensure_weekly_xp(session: Session) -> None:
    now = dt.datetime.now(dt.UTC)
    start, end = week_bounds(now)
    for entry in LEADERBOARD_USERS:
        user = session.scalar(select(User).where(User.username == entry["username"]))
        if user is None:
            continue
        current = session.scalar(
            select(func.coalesce(func.sum(XpEvent.amount), 0)).where(
                XpEvent.user_id == user.id,
                XpEvent.created_at >= start,
                XpEvent.created_at < end,
            )
        )
        current_xp = int(current) if current is not None else 0
        missing = entry["xp"] - current_xp
        if missing > 0:
            session.add(
                XpEvent(user_id=user.id, lesson_attempt_id=None, amount=missing, reason="seed")
            )


def _ensure_demo_awards(session: Session) -> None:
    user = session.scalar(select(User).where(User.email == DEMO_EMAIL))
    if user is None:
        return
    AchievementService(session, SystemClock()).check_and_award(user.id, attempt=None)
