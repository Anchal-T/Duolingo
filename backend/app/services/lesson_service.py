"""Lesson attempt lifecycle.

The service enforces, in order: enrollment, prerequisite unlocks, heart
availability, attempt ownership, attempt state, and strict answer ordering.
Answer submission and completion each mutate state inside the caller's
transaction; the HTTP layer commits.

Correct answers are never included in start/resume payloads — exercises are
serialized without correctness data.
"""

from __future__ import annotations

import datetime as dt

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.clock import Clock
from app.core.config import settings
from app.core.errors import ConflictError, NotFoundError, PermissionDeniedError
from app.models.attempts import (
    AttemptMode,
    AttemptStatus,
    ExerciseAttempt,
    FailureReason,
    LessonAttempt,
    LessonProgress,
)
from app.models.content import Exercise, ExerciseType, Lesson
from app.models.user import CourseEnrollment
from app.schemas.attempt import AnswerCommand, AnswerResult, CompleteResult
from app.schemas.lesson import (
    Exercise as ExercisePayload,
)
from app.schemas.lesson import (
    FillBlankExercise,
    LessonStartResponse,
    LessonSummary,
    MatchItem,
    MatchPairsExercise,
    MultipleChoiceExercise,
    OptionItem,
    TokenItem,
    TranslateExercise,
    TypeAnswerExercise,
)
from app.services.answer_evaluators import evaluate
from app.services.gamification_service import GamificationService


class LessonService:
    def __init__(self, session: Session, clock: Clock, gamification: GamificationService) -> None:
        self._session = session
        self._clock = clock
        self._gamification = gamification

    # -- start / resume -----------------------------------------------------

    def start_attempt(
        self,
        user_id: int,
        lesson_id: int,
        request_id: str,
        mode: AttemptMode = AttemptMode.STANDARD,
    ) -> LessonStartResponse:
        lesson = self._session.get(Lesson, lesson_id)
        if lesson is None:
            raise NotFoundError("Lesson not found")

        self._assert_lesson_available(user_id, lesson)

        existing = self._session.scalar(
            select(LessonAttempt).where(LessonAttempt.client_request_id == request_id)
        )
        if existing is not None:
            if existing.user_id != user_id:
                raise PermissionDeniedError("This attempt belongs to another user")
            self._enforce_deadline(existing)
            return self._serialize_attempt(existing)

        hearts, _ = self._gamification.effective_hearts(user_id)
        if mode is AttemptMode.STANDARD and hearts <= 0:
            raise PermissionDeniedError("You are out of hearts")
        if mode is AttemptMode.LEGENDARY:
            progress = self._session.get(LessonProgress, (user_id, lesson.id))
            if progress is None:
                raise PermissionDeniedError("Complete this lesson before Legendary")

        now = self._clock.now()
        attempt = LessonAttempt(
            user_id=user_id,
            lesson_id=lesson.id,
            client_request_id=request_id,
            status=AttemptStatus.IN_PROGRESS,
            mode=mode,
            current_position=1,
            starting_hearts=hearts,
            challenge_lives_starting=(
                settings.legendary_lives if mode is AttemptMode.LEGENDARY else 0
            ),
            deadline_at=(
                now + dt.timedelta(seconds=settings.legendary_time_seconds)
                if mode is AttemptMode.LEGENDARY
                else None
            ),
        )
        self._session.add(attempt)
        try:
            self._session.flush()
        except IntegrityError:
            # Concurrent retry of the same request_id (React Strict Mode).
            self._session.rollback()
            raced = self._session.scalar(
                select(LessonAttempt).where(LessonAttempt.client_request_id == request_id)
            )
            if raced is None or raced.user_id != user_id:
                raise ConflictError("Could not start this lesson") from None
            return self._serialize_attempt(raced)
        return self._serialize_attempt(attempt)

    def get_attempt(self, user_id: int, attempt_id: int) -> LessonStartResponse:
        attempt = self._load_owned_attempt(user_id, attempt_id)
        self._enforce_deadline(attempt)
        return self._serialize_attempt(attempt)

    # -- answering ----------------------------------------------------------

    def submit_answer(self, user_id: int, attempt_id: int, command: AnswerCommand) -> AnswerResult:
        attempt = self._load_owned_attempt(user_id, attempt_id)
        self._enforce_deadline(attempt)
        if attempt.status is not AttemptStatus.IN_PROGRESS:
            raise ConflictError("This attempt is already finished")

        expected = self._next_exercise(attempt)
        if expected is None:
            raise ConflictError("All exercises have been answered")
        if command.exercise_id != expected.id:
            raise ConflictError("Answer submitted out of order")

        evaluation = evaluate(expected, command)

        record = ExerciseAttempt(
            lesson_attempt_id=attempt.id,
            exercise_id=expected.id,
            submitted_answer=command.model_dump(mode="json"),
            is_correct=evaluation.is_correct,
        )
        self._session.add(record)
        try:
            self._session.flush()
        except IntegrityError as exc:
            raise ConflictError("This exercise was already answered") from exc

        if evaluation.is_correct:
            attempt.score += 1
        elif attempt.mode is AttemptMode.LEGENDARY:
            attempt.challenge_lives_lost += 1
            if attempt.challenge_lives_lost >= attempt.challenge_lives_starting:
                attempt.status = AttemptStatus.FAILED
                attempt.failure_reason = FailureReason.OUT_OF_LIVES.value
                attempt.completed_at = self._clock.now()
        else:
            attempt.hearts_lost += 1
            new_hearts = self._gamification.apply_wrong_answer(user_id, record.id)
            if new_hearts == 0:
                attempt.status = AttemptStatus.FAILED
                attempt.completed_at = self._clock.now()

        attempt.current_position += 1
        answered, total = self._progress_counts(attempt)
        hearts, _ = self._gamification.effective_hearts(user_id)
        ready_to_complete = attempt.status is AttemptStatus.IN_PROGRESS and answered == total

        return AnswerResult(
            exercise_id=expected.id,
            is_correct=evaluation.is_correct,
            correct_answer=evaluation.correct_answer,
            explanation=expected.explanation,
            hearts_left=hearts,
            answered=answered,
            total=total,
            status=attempt.status.value,
            ready_to_complete=ready_to_complete,
            challenge_lives_left=self._lives_left(attempt),
            deadline_at=attempt.deadline_at,
            failure_reason=attempt.failure_reason,
        )

    def complete_attempt(self, user_id: int, attempt_id: int) -> CompleteResult:
        attempt = self._load_owned_attempt(user_id, attempt_id)
        self._enforce_deadline(attempt)
        if attempt.status is not AttemptStatus.IN_PROGRESS:
            raise ConflictError("This attempt is already finished")

        answered, total = self._progress_counts(attempt)
        if answered < total:
            raise ConflictError("Not all exercises have been answered")

        award = self._gamification.award_lesson_completion(user_id, attempt)
        return CompleteResult(
            attempt_id=attempt.id,
            status=attempt.status.value,
            xp_awarded=award.xp_awarded,
            score=award.score,
            total_xp=award.total_xp,
            current_streak=award.current_streak,
            hearts_left=award.hearts_left,
            mode=attempt.mode.value,
            new_achievements=list(award.new_achievements),
        )

    # -- helpers ------------------------------------------------------------

    def _load_owned_attempt(self, user_id: int, attempt_id: int) -> LessonAttempt:
        attempt = self._session.get(LessonAttempt, attempt_id)
        if attempt is None:
            raise NotFoundError("Attempt not found")
        if attempt.user_id != user_id:
            raise PermissionDeniedError("This attempt belongs to another user")
        return attempt

    def _enforce_deadline(self, attempt: LessonAttempt) -> None:
        if attempt.mode is not AttemptMode.LEGENDARY:
            return
        if attempt.status is not AttemptStatus.IN_PROGRESS:
            return
        if attempt.deadline_at is None or self._clock.now() < attempt.deadline_at:
            return
        attempt.status = AttemptStatus.FAILED
        attempt.failure_reason = FailureReason.TIME_EXPIRED.value
        attempt.completed_at = self._clock.now()

    @staticmethod
    def _lives_left(attempt: LessonAttempt) -> int | None:
        if attempt.mode is not AttemptMode.LEGENDARY:
            return None
        return max(0, attempt.challenge_lives_starting - attempt.challenge_lives_lost)

    def _assert_lesson_available(self, user_id: int, lesson: Lesson) -> None:
        course_id = lesson.skill.unit.course_id
        enrolled = self._session.scalar(
            select(CourseEnrollment).where(
                CourseEnrollment.user_id == user_id,
                CourseEnrollment.course_id == course_id,
                CourseEnrollment.is_active.is_(True),
            )
        )
        if enrolled is None:
            raise PermissionDeniedError("You are not enrolled in this course")

        prerequisites = {p.prerequisite_skill_id for p in lesson.skill.prerequisites}
        if not prerequisites:
            return

        # A prerequisite skill is complete only when every one of its lessons
        # has a progress row. Fetch all candidate lessons up front.
        prereq_lessons = self._session.scalars(
            select(Lesson).where(Lesson.skill_id.in_(prerequisites))
        ).all()
        completed_lesson_ids = set(
            self._session.scalars(
                select(LessonProgress.lesson_id).where(
                    LessonProgress.user_id == user_id,
                    LessonProgress.lesson_id.in_([lesson_row.id for lesson_row in prereq_lessons]),
                )
            ).all()
        )
        for prereq_id in prerequisites:
            skill_lessons = [row for row in prereq_lessons if row.skill_id == prereq_id]
            if not all(row.id in completed_lesson_ids for row in skill_lessons):
                raise PermissionDeniedError("Complete prerequisite skills to unlock this lesson")

    def _next_exercise(self, attempt: LessonAttempt) -> Exercise | None:
        return self._session.scalar(
            select(Exercise)
            .where(Exercise.lesson_id == attempt.lesson_id)
            .order_by(Exercise.position)
            .offset(attempt.current_position - 1)
            .limit(1)
        )

    def _progress_counts(self, attempt: LessonAttempt) -> tuple[int, int]:
        answered = self._session.scalar(
            select(func.count())
            .select_from(ExerciseAttempt)
            .where(ExerciseAttempt.lesson_attempt_id == attempt.id)
        )
        total = self._session.scalar(
            select(func.count())
            .select_from(Exercise)
            .where(Exercise.lesson_id == attempt.lesson_id)
        )
        return int(answered or 0), int(total or 0)

    def _serialize_attempt(self, attempt: LessonAttempt) -> LessonStartResponse:
        lesson = attempt.lesson
        exercises = self._session.scalars(
            select(Exercise).where(Exercise.lesson_id == lesson.id).order_by(Exercise.position)
        ).all()
        answered, _ = self._progress_counts(attempt)
        return LessonStartResponse(
            attempt_id=attempt.id,
            lesson=LessonSummary(
                id=lesson.id,
                title=lesson.title,
                position=lesson.position,
                xp_reward=lesson.xp_reward,
            ),
            exercises=[serialize_exercise(exercise) for exercise in exercises],
            total_exercises=len(exercises),
            starting_hearts=attempt.starting_hearts,
            status=attempt.status.value,
            answered=answered,
            mode=attempt.mode.value,
            deadline_at=attempt.deadline_at,
            challenge_lives_left=self._lives_left(attempt),
            failure_reason=attempt.failure_reason,
        )


def serialize_exercise(exercise: Exercise) -> ExercisePayload:
    """Serialize an exercise without any correctness information."""
    common = {
        "id": exercise.id,
        "prompt": exercise.prompt,
        "instruction": exercise.instruction,
        "speech_text": exercise.speech_text,
        "speech_locale": exercise.speech_locale,
    }
    if exercise.type is ExerciseType.MULTIPLE_CHOICE:
        return MultipleChoiceExercise(
            **common,
            type=ExerciseType.MULTIPLE_CHOICE.value,
            options=[OptionItem(id=option.id, text=option.text) for option in exercise.options],
        )
    if exercise.type is ExerciseType.TRANSLATE:
        return TranslateExercise(
            **common,
            type=ExerciseType.TRANSLATE.value,
            word_bank=[
                TokenItem(id=token.id, text=token.text) for token in exercise.word_bank_tokens
            ],
        )
    if exercise.type is ExerciseType.MATCH_PAIRS:
        return MatchPairsExercise(
            **common,
            type=ExerciseType.MATCH_PAIRS.value,
            left_items=[
                MatchItem(id=pair.id, text=pair.left_value) for pair in exercise.match_pairs
            ],
            right_items=[
                MatchItem(id=pair.id, text=pair.right_value) for pair in exercise.match_pairs
            ],
        )
    if exercise.type is ExerciseType.FILL_BLANK:
        return FillBlankExercise(**common, type=ExerciseType.FILL_BLANK.value)
    return TypeAnswerExercise(**common, type=ExerciseType.TYPE_ANSWER.value)
