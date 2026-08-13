"""Helpers for issuing and clearing auth cookies on API responses."""

from __future__ import annotations

from fastapi import Response

from app.core.config import settings
from app.services.auth_service import Tokens


def set_auth_cookies(response: Response, tokens: Tokens) -> None:
    """Set HttpOnly access and refresh cookies.

    The refresh token reaches the browser exactly once; FastAPI only ever sees
    its hash on subsequent calls.
    """
    response.set_cookie(
        key=settings.access_cookie_name,
        value=tokens.access_token,
        max_age=settings.access_token_minutes * 60,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        path="/",
    )
    response.set_cookie(
        key=settings.refresh_cookie_name,
        value=tokens.refresh_token,
        max_age=settings.refresh_token_days * 86_400,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        path="/",
    )


def clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(settings.access_cookie_name, path="/")
    response.delete_cookie(settings.refresh_cookie_name, path="/")
