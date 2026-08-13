"""Authentication flows.

FastAPI remains the authorization authority: access JWTs are short-lived and
refresh sessions rotate on every use. Raw refresh tokens are shown to the
client exactly once and only their SHA-256 hashes are persisted.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.clock import Clock
from app.core.config import settings
from app.core.errors import AuthenticationError, ConflictError
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.models.content import Course
from app.models.gamification import UserStats
from app.models.user import CourseEnrollment, RefreshSession, User
from app.schemas.auth import RegisterRequest


@dataclass(frozen=True)
class Tokens:
    access_token: str
    refresh_token: str
    expires_at: dt.datetime


class AuthService:
    def __init__(self, session: Session, clock: Clock) -> None:
        self._session = session
        self._clock = clock

    # -- public flows -------------------------------------------------------

    def register(self, data: RegisterRequest) -> tuple[User, Tokens]:
        email = data.email.lower()
        if self._session.scalar(select(User).where(User.email == email)) is not None:
            raise ConflictError("An account with this email already exists")
        if self._session.scalar(select(User).where(User.username == data.username)) is not None:
            raise ConflictError("This username is already taken")

        user = User(
            email=email,
            username=data.username,
            display_name=data.display_name or data.username,
            password_hash=hash_password(data.password),
            timezone=data.timezone,
        )
        self._session.add(user)
        self._session.flush()

        self._session.add(
            UserStats(
                user_id=user.id,
                hearts=settings.max_hearts,
                hearts_updated_at=self._clock.now(),
                daily_goal=settings.daily_goal_xp,
            )
        )
        self._enroll_in_default_course(user.id)

        tokens = self._issue_tokens(user.id)
        return user, tokens

    def login(self, email: str, password: str) -> tuple[User, Tokens]:
        user = self._session.scalar(select(User).where(User.email == email.lower()))
        # Identical error for unknown email and wrong password to avoid
        # user enumeration.
        if user is None or not user.is_active or not verify_password(password, user.password_hash):
            raise AuthenticationError("Invalid email or password")
        tokens = self._issue_tokens(user.id)
        return user, tokens

    def refresh(self, raw_token: str) -> tuple[User, Tokens]:
        token_hash = hash_refresh_token(raw_token)
        session_row = self._session.scalar(
            select(RefreshSession).where(RefreshSession.token_hash == token_hash)
        )
        now = self._clock.now()
        if (
            session_row is None
            or session_row.revoked_at is not None
            or session_row.expires_at <= now
        ):
            raise AuthenticationError("Invalid or expired refresh token")
        user = self._session.get(User, session_row.user_id)
        if user is None or not user.is_active:
            raise AuthenticationError("Invalid or expired refresh token")

        # Rotate: revoke the presented session, mint a new one.
        session_row.revoked_at = now
        self._session.flush()
        tokens = self._issue_tokens(user.id, replaced_session_id=session_row.id)
        return user, tokens

    def logout(self, raw_token: str) -> None:
        if not raw_token:
            return
        session_row = self._session.scalar(
            select(RefreshSession).where(RefreshSession.token_hash == hash_refresh_token(raw_token))
        )
        if session_row is not None and session_row.revoked_at is None:
            session_row.revoked_at = self._clock.now()

    # -- internals ----------------------------------------------------------

    def _issue_tokens(self, user_id: int, replaced_session_id: int | None = None) -> Tokens:
        access_token, expires_at = create_access_token(user_id)
        raw_refresh = generate_refresh_token()
        self._session.add(
            RefreshSession(
                user_id=user_id,
                token_hash=hash_refresh_token(raw_refresh),
                expires_at=self._clock.now() + dt.timedelta(days=settings.refresh_token_days),
                replaced_by_id=replaced_session_id,
            )
        )
        return Tokens(access_token=access_token, refresh_token=raw_refresh, expires_at=expires_at)

    def _enroll_in_default_course(self, user_id: int) -> None:
        course = self._session.scalar(
            select(Course).where(Course.is_published.is_(True)).order_by(Course.id).limit(1)
        )
        if course is not None:
            self._session.add(CourseEnrollment(user_id=user_id, course_id=course.id))
