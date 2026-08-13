"""FastAPI dependencies wiring sessions, clock, services, and identity."""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.clock import Clock, SystemClock
from app.core.config import settings
from app.core.errors import AuthenticationError
from app.core.security import decode_access_token
from app.db.session import get_session
from app.models.user import User
from app.queries.leaderboard_query import LeaderboardQuery
from app.queries.path_query import PathQuery
from app.queries.profile_query import ProfileQuery
from app.services.auth_service import AuthService
from app.services.gamification_service import GamificationService
from app.services.lesson_service import LessonService


@dataclass(frozen=True)
class Services:
    """Per-request service instances sharing one session and clock."""

    session: Session
    clock: Clock
    auth: AuthService
    gamification: GamificationService
    lessons: LessonService
    path: PathQuery
    leaderboard: LeaderboardQuery
    profile: ProfileQuery


def get_clock() -> Clock:
    return SystemClock()


def get_services(
    session: Session = Depends(get_session),
    clock: Clock = Depends(get_clock),
) -> Services:
    gamification = GamificationService(session, clock)
    return Services(
        session=session,
        clock=clock,
        auth=AuthService(session, clock),
        gamification=gamification,
        lessons=LessonService(session, clock, gamification),
        path=PathQuery(session),
        leaderboard=LeaderboardQuery(session, clock),
        profile=ProfileQuery(session, clock),
    )


def get_current_user(
    request: Request,
    services: Services = Depends(get_services),
) -> User:
    """Resolve identity from the HttpOnly access cookie and validate the JWT."""
    token = request.cookies.get(settings.access_cookie_name)
    if not token:
        raise AuthenticationError("Not authenticated")
    user_id = decode_access_token(token)
    user = services.session.get(User, user_id)
    if user is None or not user.is_active:
        raise AuthenticationError("Not authenticated")
    return user
