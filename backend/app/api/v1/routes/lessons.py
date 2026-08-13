"""Lesson metadata endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import Services, get_current_user, get_services
from app.core.errors import NotFoundError
from app.models.content import Lesson
from app.models.user import User
from app.schemas.lesson import LessonSummary

router = APIRouter(prefix="/lessons", tags=["lessons"])


@router.get("/{lesson_id}", response_model=LessonSummary)
def get_lesson(
    lesson_id: int,
    user: User = Depends(get_current_user),
    services: Services = Depends(get_services),
) -> LessonSummary:
    lesson = services.session.get(Lesson, lesson_id)
    if lesson is None:
        raise NotFoundError("Lesson not found")
    return LessonSummary(
        id=lesson.id, title=lesson.title, position=lesson.position, xp_reward=lesson.xp_reward
    )
