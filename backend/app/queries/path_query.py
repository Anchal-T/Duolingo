"""Course-path read model.

Computes, in one response, the unit/skill tree with per-skill state
(``completed | available | locked``), progress rings, and crown tiers. All
progress is derived from ``lesson_progress`` rows; nothing is cached here.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import NotFoundError, PermissionDeniedError
from app.models.attempts import LessonProgress
from app.models.content import Course, Skill, Unit
from app.models.user import CourseEnrollment
from app.schemas.course import CoursePathResponse, CourseSummary, SkillPathItem, UnitPathItem

CROWN_CAP = 5


class PathQuery:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_course_path(self, user_id: int, course_id: int) -> CoursePathResponse:
        course = self._session.scalar(
            select(Course)
            .options(
                selectinload(Course.units).selectinload(Unit.skills).selectinload(Skill.lessons),
                selectinload(Course.units)
                .selectinload(Unit.skills)
                .selectinload(Skill.prerequisites),
            )
            .where(Course.id == course_id)
        )
        if course is None:
            raise NotFoundError("Course not found")
        enrolled = self._session.scalar(
            select(CourseEnrollment).where(
                CourseEnrollment.user_id == user_id,
                CourseEnrollment.course_id == course_id,
                CourseEnrollment.is_active.is_(True),
            )
        )
        if enrolled is None:
            raise PermissionDeniedError("You are not enrolled in this course")

        units = sorted(course.units, key=lambda u: u.position)
        skills = [
            skill for unit in units for skill in sorted(unit.skills, key=lambda s: s.position)
        ]
        lesson_ids = [lesson.id for skill in skills for lesson in skill.lessons]

        progress_rows = (
            self._session.scalars(
                select(LessonProgress).where(
                    LessonProgress.user_id == user_id,
                    LessonProgress.lesson_id.in_(lesson_ids),
                )
            ).all()
            if lesson_ids
            else []
        )
        completed_lesson_ids = {row.lesson_id for row in progress_rows}
        legendary_lesson_ids = {
            row.lesson_id for row in progress_rows if row.legendary_completed_at is not None
        }

        prerequisites_by_skill: dict[int, set[int]] = {}
        for skill in skills:
            prerequisites_by_skill[skill.id] = {
                p.prerequisite_skill_id for p in skill.prerequisites
            }

        def is_completed(skill: Skill) -> bool:
            return all(lesson.id in completed_lesson_ids for lesson in skill.lessons)

        completed_skills = {skill.id for skill in skills if is_completed(skill)}

        unit_items: list[UnitPathItem] = []
        for unit in units:
            skill_items = []
            for skill in sorted(unit.skills, key=lambda s: s.position):
                total_lessons = len(skill.lessons)
                completed_lessons = sum(
                    1 for lesson in skill.lessons if lesson.id in completed_lesson_ids
                )
                prereqs = prerequisites_by_skill[skill.id]
                if completed_lessons == total_lessons:
                    state = "completed"
                elif prereqs and prereqs <= completed_skills or not prereqs:
                    state = "available"
                else:
                    state = "locked"
                ordered_lessons = sorted(skill.lessons, key=lambda lesson_row: lesson_row.position)
                lesson_ids = [lesson.id for lesson in ordered_lessons]
                next_incomplete = next(
                    (
                        lesson.id
                        for lesson in ordered_lessons
                        if lesson.id not in completed_lesson_ids
                    ),
                    None,
                )
                if next_incomplete is not None:
                    next_lesson_id = next_incomplete
                elif lesson_ids:
                    next_lesson_id = lesson_ids[0]
                else:
                    next_lesson_id = None
                next_legendary = next(
                    (
                        lesson.id
                        for lesson in ordered_lessons
                        if lesson.id not in legendary_lesson_ids
                    ),
                    lesson_ids[0] if lesson_ids else None,
                )
                skill_items.append(
                    SkillPathItem(
                        id=skill.id,
                        slug=skill.slug,
                        title=skill.title,
                        icon=skill.icon,
                        position=skill.position,
                        state=state,
                        completed_lessons=completed_lessons,
                        total_lessons=total_lessons,
                        crown_level=min(CROWN_CAP, completed_lessons),
                        lesson_ids=lesson_ids,
                        next_lesson_id=next_lesson_id,
                        legendary_completed_lessons=sum(
                            1 for lesson in ordered_lessons if lesson.id in legendary_lesson_ids
                        ),
                        legendary_total_lessons=total_lessons,
                        next_legendary_lesson_id=next_legendary if state == "completed" else None,
                        legendary_available=state == "completed",
                    )
                )
            unit_items.append(
                UnitPathItem(
                    id=unit.id,
                    title=unit.title,
                    description=unit.description,
                    position=unit.position,
                    skills=skill_items,
                )
            )

        return CoursePathResponse(
            course=CourseSummary(
                id=course.id,
                slug=course.slug,
                title=course.title,
                source_language=course.source_language,
                target_language=course.target_language,
            ),
            units=unit_items,
        )
