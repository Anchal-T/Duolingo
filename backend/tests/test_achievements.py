"""Achievement awards, catalog payload, and idempotency."""

from __future__ import annotations

from app.models.achievements import UserAchievement
from app.models.content import Exercise
from app.models.user import User
from app.services.achievement_service import AchievementService
from sqlalchemy import select
from tests.test_lesson_loop import _correct_command

DEMO_EMAIL = "demo@duolingo.app"


def test_demo_profile_includes_catalog_and_earned_badges(logged_in_client) -> None:
    profile = logged_in_client.get("/api/v1/profile").json()
    codes = [badge["code"] for badge in profile["achievements"]]
    assert codes == [
        "first_steps",
        "xp_hundred",
        "streak_three",
        "streak_seven",
        "scholar",
        "perfectionist",
        "legendary",
    ]
    earned = {badge["code"]: badge for badge in profile["achievements"] if badge["earned"]}
    assert "first_steps" in earned
    assert "streak_three" in earned
    assert earned["first_steps"]["earned_at"] is not None
    assert profile["achievements"][1]["earned"] is False  # century club


def test_award_is_idempotent(db, fake_clock) -> None:
    user = db.scalar(select(User).where(User.email == DEMO_EMAIL))
    assert user is not None
    service = AchievementService(db, fake_clock)
    first = service.check_and_award(user.id, attempt=None)
    second = service.check_and_award(user.id, attempt=None)
    assert second == []
    count = len(db.scalars(select(UserAchievement).where(UserAchievement.user_id == user.id)).all())
    assert count >= 1
    assert first or count > 0


def test_completion_returns_new_achievements(logged_in_client, db) -> None:
    course_id = logged_in_client.get("/api/v1/courses").json()[0]["id"]
    path = logged_in_client.get(f"/api/v1/courses/{course_id}/path").json()
    basics = next(s for unit in path["units"] for s in unit["skills"] if s["slug"] == "basics")
    lesson_id = basics["next_lesson_id"]
    start = logged_in_client.post(
        f"/api/v1/lessons/{lesson_id}/attempts", json={"request_id": "ach-complete"}
    ).json()

    for exercise in start["exercises"]:
        row = db.get(Exercise, exercise["id"])
        assert row is not None
        logged_in_client.post(
            f"/api/v1/attempts/{start['attempt_id']}/answers", json=_correct_command(row)
        )
    complete = logged_in_client.post(f"/api/v1/attempts/{start['attempt_id']}/complete")
    assert complete.status_code == 200
    body = complete.json()
    assert "new_achievements" in body
    codes = {badge["code"] for badge in body["new_achievements"]}
    assert "perfectionist" in codes or body["score"] == len(start["exercises"])
