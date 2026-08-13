"""Legendary challenge: unlock, timer, lives, hearts isolation, XP."""

from __future__ import annotations

import datetime as dt
import uuid

from app.db.session import SessionLocal
from app.models.attempts import LessonAttempt
from app.models.content import Exercise
from tests.test_lesson_loop import _correct_command, _lesson_id_for_skill, _wrong_command


def test_legendary_requires_completed_lesson(logged_in_client, db) -> None:
    lesson_id = _lesson_id_for_skill(db, "travel", position=1)
    response = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts",
        json={"request_id": str(uuid.uuid4()), "mode": "legendary"},
    )
    assert response.status_code == 403


def test_legendary_happy_path_awards_bonus_xp(logged_in_client, db) -> None:
    lesson_id = _lesson_id_for_skill(db, "phrases", position=1)
    before = logged_in_client.get("/api/v1/profile").json()["stats"]
    start = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts",
        json={"request_id": str(uuid.uuid4()), "mode": "legendary"},
    )
    assert start.status_code == 201
    body = start.json()
    assert body["mode"] == "legendary"
    assert body["challenge_lives_left"] == 3
    assert body["deadline_at"] is not None
    assert all(exercise.get("speech_text") for exercise in body["exercises"])
    raw = start.text
    assert "is_correct" not in raw

    attempt_id = body["attempt_id"]
    for exercise in body["exercises"]:
        row = db.get(Exercise, exercise["id"])
        assert row is not None
        result = logged_in_client.post(
            f"/api/v1/attempts/{attempt_id}/answers", json=_correct_command(row)
        )
        assert result.status_code == 200
        assert result.json()["hearts_left"] == before["hearts"]

    complete = logged_in_client.post(f"/api/v1/attempts/{attempt_id}/complete")
    assert complete.status_code == 200
    payload = complete.json()
    assert payload["xp_awarded"] == 20
    assert payload["mode"] == "legendary"
    after = logged_in_client.get("/api/v1/profile").json()
    assert after["stats"]["total_xp"] == before["total_xp"] + 20
    assert after["stats"]["hearts"] == before["hearts"]
    legendary = next(badge for badge in after["achievements"] if badge["code"] == "legendary")
    assert legendary["earned"] is True
    assert logged_in_client.post(f"/api/v1/attempts/{attempt_id}/complete").status_code == 409


def test_legendary_wrong_answer_does_not_cost_hearts(logged_in_client, db) -> None:
    lesson_id = _lesson_id_for_skill(db, "phrases", position=2)
    hearts_before = logged_in_client.get("/api/v1/profile").json()["stats"]["hearts"]
    start = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts",
        json={"request_id": str(uuid.uuid4()), "mode": "legendary"},
    ).json()
    exercise = db.get(Exercise, start["exercises"][0]["id"])
    assert exercise is not None
    result = logged_in_client.post(
        f"/api/v1/attempts/{start['attempt_id']}/answers", json=_wrong_command(exercise)
    ).json()
    assert result["is_correct"] is False
    assert result["challenge_lives_left"] == 2
    assert result["hearts_left"] == hearts_before
    assert result["status"] == "in_progress"


def test_legendary_fails_after_three_misses(logged_in_client, db) -> None:
    lesson_id = _lesson_id_for_skill(db, "phrases", position=1)
    start = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts",
        json={"request_id": str(uuid.uuid4()), "mode": "legendary"},
    ).json()
    exercises = start["exercises"]
    attempt_id = start["attempt_id"]
    last = None
    for exercise in exercises[:3]:
        row = db.get(Exercise, exercise["id"])
        assert row is not None
        last = logged_in_client.post(
            f"/api/v1/attempts/{attempt_id}/answers", json=_wrong_command(row)
        ).json()
    assert last is not None
    assert last["status"] == "failed"
    assert last["failure_reason"] == "out_of_lives"
    assert last["challenge_lives_left"] == 0


def test_legendary_deadline_fails_the_attempt(logged_in_client, db) -> None:
    lesson_id = _lesson_id_for_skill(db, "phrases", position=1)
    start = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts",
        json={"request_id": str(uuid.uuid4()), "mode": "legendary"},
    ).json()
    attempt_id = start["attempt_id"]
    with SessionLocal() as session:
        attempt = session.get(LessonAttempt, attempt_id)
        assert attempt is not None
        attempt.deadline_at = dt.datetime.now(dt.UTC) - dt.timedelta(seconds=1)
        session.commit()
    resume = logged_in_client.get(f"/api/v1/attempts/{attempt_id}")
    assert resume.status_code == 200
    assert resume.json()["status"] == "failed"
    exercise = db.get(Exercise, start["exercises"][0]["id"])
    assert exercise is not None
    blocked = logged_in_client.post(
        f"/api/v1/attempts/{attempt_id}/answers", json=_correct_command(exercise)
    )
    assert blocked.status_code == 409
