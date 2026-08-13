"""Answer evaluation for every exercise type.

Evaluation is explicit and deterministic: submitted text is normalized the same
way stored accepted answers were normalized at seed time, then compared for
equality. No fuzzy matching.

Each evaluator receives the exercise row plus the Pydantic-validated command
and returns an ``Evaluation`` with correctness and a displayable correct
answer for feedback (never leaked before the answer is scored).
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from app.core.errors import ValidationFailure
from app.models.content import Exercise, ExerciseType
from app.schemas.attempt import (
    AnswerCommand,
    FillBlankAnswer,
    MatchPairsAnswer,
    MultipleChoiceAnswer,
    TranslateAnswer,
    TypeAnswerAnswer,
)

_PUNCTUATION_RE = re.compile(r"[^\w\s'’-]|[\u2018\u2019]", re.UNICODE)
_WHITESPACE_RE = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    """Normalize for comparison: lowercase, strip punctuation, collapse spaces.

    Accents are preserved (meaningful in Spanish). Curly apostrophes are mapped
    to straight ones so "el" and "el" type with either keyboard quote.
    """
    lowered = text.lower().strip()
    dequoted = lowered.replace("\u2019", "'").replace("\u2018", "'")
    stripped = _PUNCTUATION_RE.sub(" ", dequoted)
    return _WHITESPACE_RE.sub(" ", stripped).strip()


@dataclass(frozen=True)
class Evaluation:
    is_correct: bool
    correct_answer: str | None = None


def _matches_any_accepted(exercise: Exercise, submitted: str) -> bool:
    normalized = normalize_text(submitted)
    return any(normalized == acc.normalized_text for acc in exercise.accepted_answers)


def _evaluate_multiple_choice(exercise: Exercise, command: MultipleChoiceAnswer) -> Evaluation:
    option = next((o for o in exercise.options if o.id == command.option_id), None)
    if option is None:
        raise ValidationFailure("option_id does not belong to this exercise")
    correct = next(o for o in exercise.options if o.is_correct)
    return Evaluation(is_correct=option.is_correct, correct_answer=correct.text)


def _evaluate_translate(exercise: Exercise, command: TranslateAnswer) -> Evaluation:
    tokens_by_id = {t.id: t for t in exercise.word_bank_tokens}
    if any(tid not in tokens_by_id for tid in command.token_ids):
        raise ValidationFailure("token_ids contain unknown word-bank tokens")
    submitted = " ".join(tokens_by_id[tid].text for tid in command.token_ids)
    display = " ".join(t.text for t in exercise.word_bank_tokens if not t.is_distractor)
    return Evaluation(is_correct=_matches_any_accepted(exercise, submitted), correct_answer=display)


def _evaluate_match_pairs(exercise: Exercise, command: MatchPairsAnswer) -> Evaluation:
    pairs = {p.id: p for p in exercise.match_pairs}
    submitted = {pair.left_id: pair.right_id for pair in command.pairs}
    if len(submitted) != len(command.pairs):
        raise ValidationFailure("duplicate left items in match pairs answer")
    if any(
        left_id not in pairs or right_id not in pairs for left_id, right_id in submitted.items()
    ):
        raise ValidationFailure("match pair references unknown ids")
    is_correct = all(
        pairs[left_id].right_value == pairs[right_id].right_value
        for left_id, right_id in submitted.items()
    )
    return Evaluation(is_correct=is_correct)


def _evaluate_fill_blank(exercise: Exercise, command: FillBlankAnswer) -> Evaluation:
    first = exercise.accepted_answers[0].normalized_text if exercise.accepted_answers else None
    return Evaluation(
        is_correct=_matches_any_accepted(exercise, command.text), correct_answer=first
    )


def _evaluate_type_answer(exercise: Exercise, command: TypeAnswerAnswer) -> Evaluation:
    first = exercise.accepted_answers[0].normalized_text if exercise.accepted_answers else None
    return Evaluation(
        is_correct=_matches_any_accepted(exercise, command.text), correct_answer=first
    )


_EVALUATORS: dict[ExerciseType, Callable[..., Evaluation]] = {
    ExerciseType.MULTIPLE_CHOICE: _evaluate_multiple_choice,
    ExerciseType.TRANSLATE: _evaluate_translate,
    ExerciseType.MATCH_PAIRS: _evaluate_match_pairs,
    ExerciseType.FILL_BLANK: _evaluate_fill_blank,
    ExerciseType.TYPE_ANSWER: _evaluate_type_answer,
}


def evaluate(exercise: Exercise, command: AnswerCommand) -> Evaluation:
    """Evaluate a validated command against its exercise."""
    evaluator = _EVALUATORS[exercise.type]
    return evaluator(exercise, command)
