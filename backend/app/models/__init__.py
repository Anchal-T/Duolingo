"""ORM models. Importing this package registers every model on Base.metadata."""

from app.models.achievements import Achievement, UserAchievement
from app.models.attempts import (
    AttemptMode,
    AttemptStatus,
    ExerciseAttempt,
    FailureReason,
    LessonAttempt,
    LessonProgress,
)
from app.models.content import (
    AcceptedAnswer,
    Course,
    Exercise,
    ExerciseOption,
    ExerciseType,
    Lesson,
    MatchPair,
    Skill,
    SkillPrerequisite,
    Unit,
    WordBankToken,
)
from app.models.gamification import DailyActivity, HeartEvent, UserStats, XpEvent
from app.models.user import CourseEnrollment, RefreshSession, User

__all__ = [
    "AcceptedAnswer",
    "Achievement",
    "AttemptMode",
    "AttemptStatus",
    "Course",
    "CourseEnrollment",
    "DailyActivity",
    "Exercise",
    "ExerciseAttempt",
    "ExerciseOption",
    "ExerciseType",
    "FailureReason",
    "HeartEvent",
    "Lesson",
    "LessonAttempt",
    "LessonProgress",
    "MatchPair",
    "RefreshSession",
    "Skill",
    "SkillPrerequisite",
    "Unit",
    "User",
    "UserAchievement",
    "UserStats",
    "WordBankToken",
    "XpEvent",
]
