"""Lesson metadata and sanitized exercise payloads.

Correctness data (``is_correct``, accepted answers) is deliberately absent from
these payloads; the client can never read the answer ahead of time.
"""

from __future__ import annotations

import datetime as dt
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from app.schemas.attempt import AttemptModeLiteral, AttemptStatusLiteral, FailureReasonLiteral


class ExerciseBase(BaseModel):
    id: int
    prompt: str
    instruction: str | None = None
    speech_text: str | None = None
    speech_locale: str | None = None


class OptionItem(BaseModel):
    id: int
    text: str


class TokenItem(BaseModel):
    id: int
    text: str


class MatchItem(BaseModel):
    id: int
    text: str


class MultipleChoiceExercise(ExerciseBase):
    type: Literal["multiple_choice"]
    options: list[OptionItem]


class TranslateExercise(ExerciseBase):
    type: Literal["translate"]
    word_bank: list[TokenItem]


class MatchPairsExercise(ExerciseBase):
    type: Literal["match_pairs"]
    left_items: list[MatchItem]
    right_items: list[MatchItem]


class FillBlankExercise(ExerciseBase):
    type: Literal["fill_blank"]


class TypeAnswerExercise(ExerciseBase):
    type: Literal["type_answer"]


Exercise = Annotated[
    MultipleChoiceExercise
    | TranslateExercise
    | MatchPairsExercise
    | FillBlankExercise
    | TypeAnswerExercise,
    Field(discriminator="type"),
]


class LessonSummary(BaseModel):
    id: int
    title: str
    position: int
    xp_reward: int


class LessonStartResponse(BaseModel):
    attempt_id: int
    lesson: LessonSummary
    exercises: list[Exercise]
    total_exercises: int
    starting_hearts: int
    status: AttemptStatusLiteral = "in_progress"
    answered: int = 0
    mode: AttemptModeLiteral = "standard"
    deadline_at: dt.datetime | None = None
    challenge_lives_left: int | None = None
    failure_reason: FailureReasonLiteral | None = None
