"""Answer commands and attempt-state result contracts.

Commands are a discriminated union on ``type`` so each exercise widget emits
exactly the shape its evaluator expects, and Pydantic rejects mismatched
payloads with a stable 422.
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, Field


class AnswerCommandBase(BaseModel):
    exercise_id: int


class PairAnswer(BaseModel):
    left_id: int
    right_id: int


class MultipleChoiceAnswer(AnswerCommandBase):
    type: Literal["multiple_choice"]
    option_id: int


class TranslateAnswer(AnswerCommandBase):
    type: Literal["translate"]
    token_ids: list[int]


class MatchPairsAnswer(AnswerCommandBase):
    type: Literal["match_pairs"]
    pairs: list[PairAnswer]


class FillBlankAnswer(AnswerCommandBase):
    type: Literal["fill_blank"]
    text: str


class TypeAnswerAnswer(AnswerCommandBase):
    type: Literal["type_answer"]
    text: str


AnswerCommand = Annotated[
    MultipleChoiceAnswer | TranslateAnswer | MatchPairsAnswer | FillBlankAnswer | TypeAnswerAnswer,
    Field(discriminator="type"),
]

AttemptStatusLiteral = Literal["in_progress", "completed", "failed"]


class AnswerResult(BaseModel):
    exercise_id: int
    is_correct: bool
    # Correct answer text for feedback; only present after the answer is scored.
    correct_answer: str | None = None
    explanation: str | None = None
    hearts_left: int
    answered: int
    total: int
    status: AttemptStatusLiteral
    ready_to_complete: bool = False


class CompleteResult(BaseModel):
    attempt_id: int
    status: AttemptStatusLiteral
    xp_awarded: int
    score: int
    total_xp: int
    current_streak: int
    hearts_left: int
