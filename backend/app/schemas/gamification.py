"""Gamification page contracts: profile, leaderboard, hearts, daily goal."""

from __future__ import annotations

import datetime as dt

from pydantic import BaseModel, Field

from app.schemas.auth import UserPublic


class TopStats(BaseModel):
    streak: int
    total_xp: int
    hearts: int
    hearts_max: int
    gems: int
    daily_goal: int
    daily_xp: int
    daily_goal_met: bool


class ProfileResponse(BaseModel):
    user: UserPublic
    stats: TopStats
    total_lessons_completed: int
    achievements: list[str]


class LeaderboardEntry(BaseModel):
    rank: int
    user_id: int
    username: str
    display_name: str
    total_xp: int
    current_streak: int
    is_me: bool = False


class LeaderboardResponse(BaseModel):
    entries: list[LeaderboardEntry]


class DailyGoalUpdate(BaseModel):
    daily_goal: int = Field(ge=5, le=100)


class HeartRefillResponse(BaseModel):
    hearts: int
    hearts_max: int
    next_refill_at: dt.datetime | None = None
