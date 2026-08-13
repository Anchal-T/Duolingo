"""Evaluator tests using the seeded Spanish course as fixtures."""

from __future__ import annotations

import pytest
from app.core.errors import ValidationFailure
from app.models.content import Exercise, ExerciseType
from app.schemas.attempt import (
    FillBlankAnswer,
    MatchPairsAnswer,
    MultipleChoiceAnswer,
    PairAnswer,
    TranslateAnswer,
    TypeAnswerAnswer,
)
from app.services.answer_evaluators import evaluate
from sqlalchemy import select


def _first_exercise(db, exercise_type: ExerciseType) -> Exercise:
    exercise = db.scalar(select(Exercise).where(Exercise.type == exercise_type).limit(1))
    assert exercise is not None
    return exercise


def _first_multiple_choice(db) -> Exercise:
    return _first_exercise(db, ExerciseType.MULTIPLE_CHOICE)


def test_multiple_choice_correct(db) -> None:
    exercise = _first_multiple_choice(db)
    correct = next(o for o in exercise.options if o.is_correct)
    result = evaluate(
        exercise,
        MultipleChoiceAnswer(exercise_id=exercise.id, type="multiple_choice", option_id=correct.id),
    )
    assert result.is_correct is True
    assert result.correct_answer == correct.text


def test_multiple_choice_incorrect(db) -> None:
    exercise = _first_multiple_choice(db)
    wrong = next(o for o in exercise.options if not o.is_correct)
    result = evaluate(
        exercise,
        MultipleChoiceAnswer(exercise_id=exercise.id, type="multiple_choice", option_id=wrong.id),
    )
    assert result.is_correct is False
    # Feedback still reveals the right answer after scoring.
    assert result.correct_answer is not None


def test_multiple_choice_foreign_option_rejected(db) -> None:
    exercise = _first_multiple_choice(db)
    other = db.scalar(
        select(Exercise)
        .where(Exercise.id != exercise.id, Exercise.type == ExerciseType.MULTIPLE_CHOICE)
        .limit(1)
    )
    assert other is not None
    with pytest.raises(ValidationFailure):
        evaluate(
            exercise,
            MultipleChoiceAnswer(
                exercise_id=exercise.id, type="multiple_choice", option_id=other.options[0].id
            ),
        )


def test_translate_correct_order(db) -> None:
    exercise = _first_exercise(db, ExerciseType.TRANSLATE)
    answer_tokens = [t for t in exercise.word_bank_tokens if not t.is_distractor]
    result = evaluate(
        exercise,
        TranslateAnswer(
            exercise_id=exercise.id, type="translate", token_ids=[t.id for t in answer_tokens]
        ),
    )
    assert result.is_correct is True
    # Feedback shows the answer sentence, not raw tokens.
    assert result.correct_answer == " ".join(t.text for t in answer_tokens)


def test_translate_wrong_order_is_incorrect(db) -> None:
    exercise = _first_exercise(db, ExerciseType.TRANSLATE)
    answer_tokens = [t for t in exercise.word_bank_tokens if not t.is_distractor]
    reversed_ids = list(reversed([t.id for t in answer_tokens]))
    if len(reversed_ids) < 2:
        pytest.skip("single-token translate has no order to break")
    result = evaluate(
        exercise,
        TranslateAnswer(exercise_id=exercise.id, type="translate", token_ids=reversed_ids),
    )
    assert result.is_correct is False


def test_translate_unknown_token_rejected(db) -> None:
    exercise = _first_exercise(db, ExerciseType.TRANSLATE)
    with pytest.raises(ValidationFailure):
        evaluate(
            exercise,
            TranslateAnswer(exercise_id=exercise.id, type="translate", token_ids=[999_999]),
        )


def test_match_pairs_correct(db) -> None:
    exercise = _first_exercise(db, ExerciseType.MATCH_PAIRS)
    command = MatchPairsAnswer(
        exercise_id=exercise.id,
        type="match_pairs",
        pairs=[PairAnswer(left_id=p.id, right_id=p.id) for p in exercise.match_pairs],
    )
    assert evaluate(exercise, command).is_correct is True


def test_match_pairs_wrong_mapping(db) -> None:
    exercise = _first_exercise(db, ExerciseType.MATCH_PAIRS)
    pairs = list(exercise.match_pairs)
    wrong = [PairAnswer(left_id=pairs[0].id, right_id=pairs[1].id)] + [
        PairAnswer(left_id=p.id, right_id=p.id) for p in pairs[1:]
    ]
    command = MatchPairsAnswer(exercise_id=exercise.id, type="match_pairs", pairs=wrong)
    assert evaluate(exercise, command).is_correct is False


def test_match_pairs_duplicate_left_rejected(db) -> None:
    exercise = _first_exercise(db, ExerciseType.MATCH_PAIRS)
    pairs = list(exercise.match_pairs)
    command = MatchPairsAnswer(
        exercise_id=exercise.id,
        type="match_pairs",
        pairs=[PairAnswer(left_id=pairs[0].id, right_id=pairs[0].id)] * 2,
    )
    with pytest.raises(ValidationFailure):
        evaluate(exercise, command)


def test_fill_blank_case_and_punctuation_insensitive(db) -> None:
    exercise = _first_exercise(db, ExerciseType.FILL_BLANK)
    accepted = exercise.accepted_answers[0].normalized_text
    result = evaluate(
        exercise,
        FillBlankAnswer(exercise_id=exercise.id, type="fill_blank", text=accepted.upper() + "!"),
    )
    assert result.is_correct is True


def test_fill_blank_wrong(db) -> None:
    exercise = _first_exercise(db, ExerciseType.FILL_BLANK)
    result = evaluate(
        exercise,
        FillBlankAnswer(exercise_id=exercise.id, type="fill_blank", text="zzzz"),
    )
    assert result.is_correct is False


def test_type_answer_accepts_variants(db) -> None:
    exercise = _first_exercise(db, ExerciseType.TYPE_ANSWER)
    # Accept either the accented form or the plain form if both are seeded.
    variants = [a.normalized_text for a in exercise.accepted_answers]
    assert variants
    result = evaluate(
        exercise,
        TypeAnswerAnswer(exercise_id=exercise.id, type="type_answer", text=variants[0]),
    )
    assert result.is_correct is True
