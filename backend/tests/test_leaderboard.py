"""Weekly leaderboard ranks and movement."""

from __future__ import annotations

from tests.test_lesson_loop import _complete_lesson, _lesson_id_for_skill


def test_seeded_weekly_order(logged_in_client) -> None:
    board = logged_in_client.get("/api/v1/leaderboard").json()
    assert board["league_name"] == "Ruby League"
    assert board["period_start"]
    assert board["period_end"]
    names = [entry["display_name"] for entry in board["entries"]]
    assert names[:4] == ["Pia", "Victor", "Grace", "Bob"]
    me = next(entry for entry in board["entries"] if entry["is_me"])
    assert me["display_name"] == "Demo Learner"
    assert me["weekly_xp"] == 30
    assert board["entries"][0]["zone"] == "promotion"
    assert board["entries"][0]["weekly_xp"] == 120


def test_completing_a_lesson_moves_weekly_rank(logged_in_client, db) -> None:
    before = logged_in_client.get("/api/v1/leaderboard").json()
    me_before = next(entry for entry in before["entries"] if entry["is_me"])
    lesson_id = _lesson_id_for_skill(db, "basics", position=1)
    _complete_lesson(logged_in_client, db, lesson_id)
    after = logged_in_client.get("/api/v1/leaderboard").json()
    me_after = next(entry for entry in after["entries"] if entry["is_me"])
    assert me_after["weekly_xp"] == me_before["weekly_xp"] + 10
