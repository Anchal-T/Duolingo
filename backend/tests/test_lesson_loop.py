"""End-to-end lesson loop: path states, sanitized payloads, answering, completion."""

from __future__ import annotations

import datetime as dt
import uuid

import pytest
from app.core.config import settings
from app.db.session import SessionLocal
from app.models.attempts import LessonProgress
from app.models.content import Exercise, ExerciseType, Lesson, Skill
from app.models.user import User
from app.services.gamification_service import get_user_stats
from sqlalchemy import select

DEMO_EMAIL = "demo@duolingo.app"
DEMO_PASSWORD = "password123"


@pytest.fixture()
def logged_in_client(client):
    response = client.post(
        "/api/v1/auth/login", json={"email": DEMO_EMAIL, "password": DEMO_PASSWORD}
    )
    assert response.status_code == 200
    return client


def _lesson_id_for_skill(db, skill_slug: str, position: int = 1) -> int:
    lesson = db.scalar(
        select(Lesson)
        .join(Skill, Lesson.skill_id == Skill.id)
        .where(Skill.slug == skill_slug, Lesson.position == position)
    )
    assert lesson is not None
    return lesson.id


def _wrong_command(exercise: Exercise) -> dict:
    """Build a command that is guaranteed to score incorrect."""
    if exercise.type is ExerciseType.MULTIPLE_CHOICE:
        option = next(o for o in exercise.options if not o.is_correct)
        return {"exercise_id": exercise.id, "type": "multiple_choice", "option_id": option.id}
    if exercise.type is ExerciseType.TRANSLATE:
        return {"exercise_id": exercise.id, "type": "translate", "token_ids": []}
    if exercise.type is ExerciseType.MATCH_PAIRS:
        pairs = list(exercise.match_pairs)
        wrong = [
            {"left_id": pairs[0].id, "right_id": pairs[1].id},
            *[{"left_id": p.id, "right_id": p.id} for p in pairs[1:]],
        ]
        return {"exercise_id": exercise.id, "type": "match_pairs", "pairs": wrong}
    return {
        "exercise_id": exercise.id,
        "type": exercise.type.value,
        "text": "zzzz not a real answer",
    }


def _correct_command(exercise: Exercise) -> dict:
    if exercise.type is ExerciseType.MULTIPLE_CHOICE:
        option = next(o for o in exercise.options if o.is_correct)
        return {"exercise_id": exercise.id, "type": "multiple_choice", "option_id": option.id}
    if exercise.type is ExerciseType.TRANSLATE:
        token_ids = [t.id for t in exercise.word_bank_tokens if not t.is_distractor]
        return {"exercise_id": exercise.id, "type": "translate", "token_ids": token_ids}
    if exercise.type is ExerciseType.MATCH_PAIRS:
        pairs = [{"left_id": p.id, "right_id": p.id} for p in exercise.match_pairs]
        return {"exercise_id": exercise.id, "type": "match_pairs", "pairs": pairs}
    if exercise.type is ExerciseType.FILL_BLANK:
        return {
            "exercise_id": exercise.id,
            "type": "fill_blank",
            "text": exercise.accepted_answers[0].normalized_text,
        }
    return {
        "exercise_id": exercise.id,
        "type": "type_answer",
        "text": exercise.accepted_answers[0].normalized_text,
    }


def test_course_path_states(logged_in_client, db) -> None:
    course_id = logged_in_client.get("/api/v1/courses").json()[0]["id"]
    path = logged_in_client.get(f"/api/v1/courses/{course_id}/path").json()

    states = {skill["slug"]: skill["state"] for unit in path["units"] for skill in unit["skills"]}
    # The demo learner completed both "Phrases" lessons, so "Basics" is next.
    assert states["phrases"] == "completed"
    assert states["basics"] == "available"
    assert states["food"] == "locked"
    assert states["travel"] == "locked"
    assert path["units"][0]["skills"][0]["crown_level"] == 2

    skills = {skill["slug"]: skill for unit in path["units"] for skill in unit["skills"]}
    phrases_lessons = skills["phrases"]["lesson_ids"]
    basics_lessons = skills["basics"]["lesson_ids"]
    assert skills["phrases"]["next_lesson_id"] == phrases_lessons[0]
    assert skills["basics"]["completed_lessons"] == 1
    assert skills["basics"]["next_lesson_id"] == basics_lessons[1]
    demo = db.scalar(select(User).where(User.email == DEMO_EMAIL))
    assert demo is not None
    completed_ids = set(
        db.scalars(
            select(LessonProgress.lesson_id).where(LessonProgress.user_id == demo.id)
        ).all()
    )
    assert skills["basics"]["next_lesson_id"] not in completed_ids


def test_path_requires_auth(client) -> None:
    assert client.get("/api/v1/courses/1/path").status_code == 401


def test_start_lesson_returns_sanitized_exercises(logged_in_client, db) -> None:
    lesson_id = _lesson_id_for_skill(db, "basics", position=1)
    response = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts",
        json={"request_id": str(uuid.uuid4())},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["lesson"]["id"] == lesson_id
    assert body["total_exercises"] == len(body["exercises"])
    assert body["starting_hearts"] == 5

    raw = response.text
    # Correctness data must never reach the client.
    assert "is_correct" not in raw
    assert "accepted" not in raw
    assert "distractor" not in raw

    exercise_types = {exercise["type"] for exercise in body["exercises"]}
    assert ExerciseType.MULTIPLE_CHOICE.value in exercise_types
    assert all(exercise.get("explanation") in (None, "") for exercise in body["exercises"])


def test_start_lesson_is_idempotent(logged_in_client, db) -> None:
    lesson_id = _lesson_id_for_skill(db, "basics", position=1)
    request_id = str(uuid.uuid4())
    first = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts", json={"request_id": request_id}
    )
    second = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts", json={"request_id": request_id}
    )
    assert first.status_code == 201 and second.status_code == 201
    assert first.json()["attempt_id"] == second.json()["attempt_id"]


def test_locked_lesson_is_rejected(logged_in_client, db) -> None:
    lesson_id = _lesson_id_for_skill(db, "travel", position=1)
    response = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts", json={"request_id": str(uuid.uuid4())}
    )
    assert response.status_code == 403


def _complete_lesson(client, db, lesson_id: int) -> dict:
    """Start, answer correctly, and complete a lesson; return the result body."""
    start = client.post(
        f"/api/v1/lessons/{lesson_id}/attempts", json={"request_id": str(uuid.uuid4())}
    ).json()
    attempt_id = start["attempt_id"]
    exercises = {exercise["id"]: exercise for exercise in start["exercises"]}
    for exercise_id in exercises:
        row = db.get(Exercise, exercise_id)
        assert row is not None
        response = client.post(f"/api/v1/attempts/{attempt_id}/answers", json=_correct_command(row))
        assert response.status_code == 200
    response = client.post(f"/api/v1/attempts/{attempt_id}/complete")
    assert response.status_code == 200
    return response.json()


def test_happy_path_through_completion(logged_in_client, db) -> None:
    lesson_id = _lesson_id_for_skill(db, "basics", position=1)
    start = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts", json={"request_id": str(uuid.uuid4())}
    ).json()
    attempt_id = start["attempt_id"]

    exercises = {exercise["id"]: exercise for exercise in start["exercises"]}
    ready = False
    for answered, exercise_id in enumerate(exercises, start=1):
        row = db.get(Exercise, exercise_id)
        assert row is not None
        response = logged_in_client.post(
            f"/api/v1/attempts/{attempt_id}/answers", json=_correct_command(row)
        )
        assert response.status_code == 200
        result = response.json()
        assert result["is_correct"] is True
        assert result["answered"] == answered
        assert result["total"] == len(exercises)
        ready = result["ready_to_complete"]
    assert ready is True

    before = logged_in_client.get("/api/v1/profile").json()["stats"]["total_xp"]
    complete = logged_in_client.post(f"/api/v1/attempts/{attempt_id}/complete")
    assert complete.status_code == 200
    body = complete.json()
    assert body["status"] == "completed"
    assert body["xp_awarded"] == 10
    assert body["total_xp"] == before + 10

    # Idempotency: completing again conflicts.
    assert logged_in_client.post(f"/api/v1/attempts/{attempt_id}/complete").status_code == 409

    # Complete the skill's second lesson so "basics" becomes fully completed.
    second_lesson = _lesson_id_for_skill(db, "basics", position=2)
    _complete_lesson(logged_in_client, db, second_lesson)

    course_id = logged_in_client.get("/api/v1/courses").json()[0]["id"]
    path = logged_in_client.get(f"/api/v1/courses/{course_id}/path").json()
    basics = next(s for unit in path["units"] for s in unit["skills"] if s["slug"] == "basics")
    assert basics["state"] == "completed"


def test_complete_before_all_answers_conflicts(logged_in_client, db) -> None:
    lesson_id = _lesson_id_for_skill(db, "basics", position=1)
    start = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts", json={"request_id": str(uuid.uuid4())}
    ).json()
    response = logged_in_client.post(f"/api/v1/attempts/{start['attempt_id']}/complete")
    assert response.status_code == 409


def test_duplicate_and_out_of_order_answers_conflict(logged_in_client, db) -> None:
    lesson_id = _lesson_id_for_skill(db, "basics", position=1)
    start = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts", json={"request_id": str(uuid.uuid4())}
    ).json()
    attempt_id = start["attempt_id"]
    exercises = [db.get(Exercise, exercise["id"]) for exercise in start["exercises"]]

    # Answering the second exercise first is out of order.
    out_of_order = logged_in_client.post(
        f"/api/v1/attempts/{attempt_id}/answers", json=_correct_command(exercises[1])
    )
    assert out_of_order.status_code == 409

    first = logged_in_client.post(
        f"/api/v1/attempts/{attempt_id}/answers", json=_correct_command(exercises[0])
    )
    assert first.status_code == 200

    duplicate = logged_in_client.post(
        f"/api/v1/attempts/{attempt_id}/answers", json=_correct_command(exercises[0])
    )
    assert duplicate.status_code == 409


def test_wrong_answer_costs_a_heart_and_failure_at_zero(logged_in_client, db) -> None:
    user = db.scalar(select(User).where(User.email == DEMO_EMAIL))
    assert user is not None
    # Use a dedicated session so the API request (a separate session) is not
    # racing this fixture's identity map under the optimistic lock.
    with SessionLocal() as s:
        stats = get_user_stats(s, user.id)
        assert stats is not None
        stats.hearts = 1
        s.commit()

    lesson_id = _lesson_id_for_skill(db, "basics", position=1)
    start = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts", json={"request_id": str(uuid.uuid4())}
    ).json()
    attempt_id = start["attempt_id"]
    exercise = db.get(Exercise, start["exercises"][0]["id"])
    assert exercise is not None

    command = _wrong_command(exercise)

    response = logged_in_client.post(f"/api/v1/attempts/{attempt_id}/answers", json=command)
    assert response.status_code == 200
    result = response.json()
    assert result["is_correct"] is False
    assert result["hearts_left"] == 0
    assert result["status"] == "failed"

    # A failed attempt cannot continue.
    later = logged_in_client.post(
        f"/api/v1/attempts/{attempt_id}/answers", json=_correct_command(exercise)
    )
    assert later.status_code == 409

    # Restore hearts so subsequent tests are independent.
    with SessionLocal() as s:
        stats = get_user_stats(s, user.id)
        assert stats is not None
        stats.hearts = settings.max_hearts
        stats.hearts_updated_at = dt.datetime.now(dt.UTC)
        s.commit()


def test_resume_returns_answered_count(logged_in_client, db) -> None:
    lesson_id = _lesson_id_for_skill(db, "basics", position=1)
    start = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts", json={"request_id": str(uuid.uuid4())}
    ).json()
    attempt_id = start["attempt_id"]
    exercise = db.get(Exercise, start["exercises"][0]["id"])
    assert exercise is not None
    logged_in_client.post(f"/api/v1/attempts/{attempt_id}/answers", json=_correct_command(exercise))

    resume = logged_in_client.get(f"/api/v1/attempts/{attempt_id}")
    assert resume.status_code == 200
    assert resume.json()["answered"] == 1
