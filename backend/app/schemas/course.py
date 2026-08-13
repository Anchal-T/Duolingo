"""Course catalog and learning-path response contracts."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict

SkillState = Literal["completed", "available", "locked"]


class CourseSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    title: str
    source_language: str
    target_language: str


class SkillPathItem(BaseModel):
    id: int
    slug: str
    title: str
    icon: str
    position: int
    state: SkillState
    completed_lessons: int
    total_lessons: int
    # Crown tier derived from completion count (0 = none, 1-5).
    crown_level: int
    # Ordered lesson ids for navigation into the player.
    lesson_ids: list[int]
    # First incomplete lesson, or the first lesson when the skill is done (practice).
    next_lesson_id: int | None = None
    legendary_completed_lessons: int = 0
    legendary_total_lessons: int = 0
    next_legendary_lesson_id: int | None = None
    legendary_available: bool = False


class UnitPathItem(BaseModel):
    id: int
    title: str
    description: str | None = None
    position: int
    skills: list[SkillPathItem]


class CoursePathResponse(BaseModel):
    course: CourseSummary
    units: list[UnitPathItem]
