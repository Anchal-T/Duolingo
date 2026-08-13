"""Course catalog and learning path endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select

from app.api.deps import Services, get_current_user, get_services
from app.models.content import Course
from app.models.user import User
from app.schemas.course import CoursePathResponse, CourseSummary

router = APIRouter(prefix="/courses", tags=["courses"])


@router.get("", response_model=list[CourseSummary])
def list_courses(services: Services = Depends(get_services)) -> list[CourseSummary]:
    courses = services.session.scalars(
        select(Course).where(Course.is_published.is_(True)).order_by(Course.id)
    ).all()
    return [CourseSummary.model_validate(course) for course in courses]


@router.get("/{course_id}/path", response_model=CoursePathResponse)
def get_course_path(
    course_id: int,
    user: User = Depends(get_current_user),
    services: Services = Depends(get_services),
) -> CoursePathResponse:
    return services.path.get_course_path(user.id, course_id)
