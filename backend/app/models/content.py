"""Course tree (course → units → skills → lessons → exercises) and exercise content.

Correctness-bearing fields (``is_correct``, accepted answers, pair mappings)
are stored relationally and never serialized to lesson-start payloads.
"""

from __future__ import annotations

import enum
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Enum,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.user import CourseEnrollment


class ExerciseType(enum.StrEnum):
    MULTIPLE_CHOICE = "multiple_choice"
    TRANSLATE = "translate"
    MATCH_PAIRS = "match_pairs"
    FILL_BLANK = "fill_blank"
    TYPE_ANSWER = "type_answer"


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    source_language: Mapped[str] = mapped_column(String(50), nullable=False)
    target_language: Mapped[str] = mapped_column(String(50), nullable=False)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    units: Mapped[list[Unit]] = relationship(back_populates="course", order_by="Unit.position")
    enrollments: Mapped[list[CourseEnrollment]] = relationship(back_populates="course")


class Unit(Base):
    __tablename__ = "units"
    __table_args__ = (
        UniqueConstraint("course_id", "position", name="uq_units_course_position"),
        CheckConstraint("position > 0", name="position_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    position: Mapped[int] = mapped_column(nullable=False)

    course: Mapped[Course] = relationship(back_populates="units")
    skills: Mapped[list[Skill]] = relationship(back_populates="unit", order_by="Skill.position")


class Skill(Base):
    __tablename__ = "skills"
    __table_args__ = (
        UniqueConstraint("unit_id", "position", name="uq_skills_unit_position"),
        UniqueConstraint("slug", name="uq_skills_slug"),
        CheckConstraint("position > 0", name="position_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    unit_id: Mapped[int] = mapped_column(
        ForeignKey("units.id", ondelete="CASCADE"), index=True, nullable=False
    )
    slug: Mapped[str] = mapped_column(String(100), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    icon: Mapped[str] = mapped_column(String(20), default="star", nullable=False)
    position: Mapped[int] = mapped_column(nullable=False)

    unit: Mapped[Unit] = relationship(back_populates="skills")
    lessons: Mapped[list[Lesson]] = relationship(back_populates="skill", order_by="Lesson.position")
    prerequisites: Mapped[list[SkillPrerequisite]] = relationship(
        back_populates="skill", foreign_keys="SkillPrerequisite.skill_id"
    )
    dependents: Mapped[list[SkillPrerequisite]] = relationship(
        back_populates="prerequisite_skill", foreign_keys="SkillPrerequisite.prerequisite_skill_id"
    )


class SkillPrerequisite(Base):
    __tablename__ = "skill_prerequisites"
    __table_args__ = (
        CheckConstraint("skill_id != prerequisite_skill_id", name="no_self_dependency"),
    )

    skill_id: Mapped[int] = mapped_column(
        ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True, nullable=False
    )
    prerequisite_skill_id: Mapped[int] = mapped_column(
        ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True, nullable=False
    )

    skill: Mapped[Skill] = relationship(back_populates="prerequisites", foreign_keys=[skill_id])
    prerequisite_skill: Mapped[Skill] = relationship(
        back_populates="dependents", foreign_keys=[prerequisite_skill_id]
    )


class Lesson(Base):
    __tablename__ = "lessons"
    __table_args__ = (
        UniqueConstraint("skill_id", "position", name="uq_lessons_skill_position"),
        CheckConstraint("position > 0", name="position_positive"),
        CheckConstraint("xp_reward > 0", name="xp_reward_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    skill_id: Mapped[int] = mapped_column(
        ForeignKey("skills.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    position: Mapped[int] = mapped_column(nullable=False)
    xp_reward: Mapped[int] = mapped_column(default=10, nullable=False)

    skill: Mapped[Skill] = relationship(back_populates="lessons")
    exercises: Mapped[list[Exercise]] = relationship(
        back_populates="lesson", order_by="Exercise.position"
    )


class Exercise(Base):
    __tablename__ = "exercises"
    __table_args__ = (
        UniqueConstraint("lesson_id", "position", name="uq_exercises_lesson_position"),
        CheckConstraint("position > 0", name="position_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    lesson_id: Mapped[int] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"), index=True, nullable=False
    )
    type: Mapped[ExerciseType] = mapped_column(
        Enum(ExerciseType, native_enum=False, length=20), nullable=False, index=True
    )
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    instruction: Mapped[str | None] = mapped_column(Text, nullable=True)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    speech_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    speech_locale: Mapped[str | None] = mapped_column(String(16), nullable=True)
    position: Mapped[int] = mapped_column(nullable=False)

    lesson: Mapped[Lesson] = relationship(back_populates="exercises")
    options: Mapped[list[ExerciseOption]] = relationship(
        back_populates="exercise", order_by="ExerciseOption.position"
    )
    accepted_answers: Mapped[list[AcceptedAnswer]] = relationship(back_populates="exercise")
    word_bank_tokens: Mapped[list[WordBankToken]] = relationship(
        back_populates="exercise", order_by="WordBankToken.position"
    )
    match_pairs: Mapped[list[MatchPair]] = relationship(
        back_populates="exercise", order_by="MatchPair.position"
    )


class ExerciseOption(Base):
    __tablename__ = "exercise_options"
    __table_args__ = (
        UniqueConstraint("exercise_id", "position", name="uq_exercise_options_exercise_position"),
        CheckConstraint("position > 0", name="position_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    exercise_id: Mapped[int] = mapped_column(
        ForeignKey("exercises.id", ondelete="CASCADE"), index=True, nullable=False
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    position: Mapped[int] = mapped_column(nullable=False)

    exercise: Mapped[Exercise] = relationship(back_populates="options")


class AcceptedAnswer(Base):
    __tablename__ = "accepted_answers"
    __table_args__ = (
        UniqueConstraint(
            "exercise_id", "normalized_text", name="uq_accepted_answers_exercise_text"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    exercise_id: Mapped[int] = mapped_column(
        ForeignKey("exercises.id", ondelete="CASCADE"), index=True, nullable=False
    )
    # Stored normalized (lowercased, trimmed, punctuation-stripped) so
    # evaluation is explicit and deterministic rather than fuzzy.
    normalized_text: Mapped[str] = mapped_column(Text, nullable=False)

    exercise: Mapped[Exercise] = relationship(back_populates="accepted_answers")


class WordBankToken(Base):
    __tablename__ = "word_bank_tokens"
    __table_args__ = (
        UniqueConstraint("exercise_id", "position", name="uq_word_bank_tokens_exercise_position"),
        CheckConstraint("position > 0", name="position_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    exercise_id: Mapped[int] = mapped_column(
        ForeignKey("exercises.id", ondelete="CASCADE"), index=True, nullable=False
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    is_distractor: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    position: Mapped[int] = mapped_column(nullable=False)

    exercise: Mapped[Exercise] = relationship(back_populates="word_bank_tokens")


class MatchPair(Base):
    __tablename__ = "match_pairs"
    __table_args__ = (
        UniqueConstraint("exercise_id", "position", name="uq_match_pairs_exercise_position"),
        CheckConstraint("position > 0", name="position_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    exercise_id: Mapped[int] = mapped_column(
        ForeignKey("exercises.id", ondelete="CASCADE"), index=True, nullable=False
    )
    left_value: Mapped[str] = mapped_column(Text, nullable=False)
    right_value: Mapped[str] = mapped_column(Text, nullable=False)
    position: Mapped[int] = mapped_column(nullable=False)

    exercise: Mapped[Exercise] = relationship(back_populates="match_pairs")
