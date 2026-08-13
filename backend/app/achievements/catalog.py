"""Static achievement catalog used by the seeder and AchievementService."""

from __future__ import annotations

from typing import TypedDict


class AchievementDef(TypedDict):
    code: str
    title: str
    description: str
    icon: str
    category: str
    target: int
    sort_order: int


ACHIEVEMENT_CATALOG: list[AchievementDef] = [
    {
        "code": "first_steps",
        "title": "First Steps",
        "description": "Complete your first lesson.",
        "icon": "flag",
        "category": "progress",
        "target": 1,
        "sort_order": 1,
    },
    {
        "code": "xp_hundred",
        "title": "Century Club",
        "description": "Earn 100 total XP.",
        "icon": "lightning",
        "category": "xp",
        "target": 100,
        "sort_order": 2,
    },
    {
        "code": "streak_three",
        "title": "On a Roll",
        "description": "Reach a 3-day streak.",
        "icon": "flame",
        "category": "streak",
        "target": 3,
        "sort_order": 3,
    },
    {
        "code": "streak_seven",
        "title": "Week Warrior",
        "description": "Reach a 7-day streak.",
        "icon": "flame",
        "category": "streak",
        "target": 7,
        "sort_order": 4,
    },
    {
        "code": "scholar",
        "title": "Scholar",
        "description": "Finish 10 lessons.",
        "icon": "book",
        "category": "progress",
        "target": 10,
        "sort_order": 5,
    },
    {
        "code": "perfectionist",
        "title": "Perfectionist",
        "description": "Complete a lesson with every answer correct.",
        "icon": "star",
        "category": "skill",
        "target": 1,
        "sort_order": 6,
    },
    {
        "code": "legendary",
        "title": "Legendary",
        "description": "Win your first Legendary challenge.",
        "icon": "crown",
        "category": "challenge",
        "target": 1,
        "sort_order": 7,
    },
]
