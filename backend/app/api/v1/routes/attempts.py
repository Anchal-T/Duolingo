"""Lesson attempt endpoints — the core lesson loop."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.api.deps import Services, get_current_user, get_services
from app.models.attempts import AttemptMode
from app.models.user import User
from app.schemas.attempt import AnswerCommand, AnswerResult, AttemptModeLiteral, CompleteResult
from app.schemas.lesson import LessonStartResponse

router = APIRouter(tags=["attempts"])


class StartAttemptRequest(BaseModel):
    # Client-generated idempotency key; retrying the same start returns the
    # existing attempt instead of creating a duplicate.
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()), min_length=8, max_length=64)
    mode: AttemptModeLiteral = "standard"


@router.post("/lessons/{lesson_id}/attempts", response_model=LessonStartResponse, status_code=201)
def start_attempt(
    lesson_id: int,
    payload: StartAttemptRequest,
    user: User = Depends(get_current_user),
    services: Services = Depends(get_services),
) -> LessonStartResponse:
    return services.lessons.start_attempt(
        user.id, lesson_id, payload.request_id, AttemptMode(payload.mode)
    )


@router.get("/attempts/{attempt_id}", response_model=LessonStartResponse)
def get_attempt(
    attempt_id: int,
    user: User = Depends(get_current_user),
    services: Services = Depends(get_services),
) -> LessonStartResponse:
    return services.lessons.get_attempt(user.id, attempt_id)


@router.post("/attempts/{attempt_id}/answers", response_model=AnswerResult)
def submit_answer(
    attempt_id: int,
    command: AnswerCommand,
    user: User = Depends(get_current_user),
    services: Services = Depends(get_services),
) -> AnswerResult:
    return services.lessons.submit_answer(user.id, attempt_id, command)


@router.post("/attempts/{attempt_id}/complete", response_model=CompleteResult)
def complete_attempt(
    attempt_id: int,
    user: User = Depends(get_current_user),
    services: Services = Depends(get_services),
) -> CompleteResult:
    return services.lessons.complete_attempt(user.id, attempt_id)
