"""Authentication endpoints (cookie-based JWT flow)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response

from app.api.cookies import clear_auth_cookies, set_auth_cookies
from app.api.deps import Services, get_current_user, get_services
from app.core.config import settings
from app.core.errors import AuthenticationError
from app.models.user import User
from app.schemas.auth import AuthResponse, LoginRequest, RegisterRequest, UserPublic
from app.schemas.common import MessageResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=AuthResponse, status_code=201)
def register(
    payload: RegisterRequest,
    response: Response,
    services: Services = Depends(get_services),
) -> AuthResponse:
    user, tokens = services.auth.register(payload)
    set_auth_cookies(response, tokens)
    return AuthResponse(user=UserPublic.model_validate(user))


@router.post("/login", response_model=AuthResponse)
def login(
    payload: LoginRequest,
    response: Response,
    services: Services = Depends(get_services),
) -> AuthResponse:
    user, tokens = services.auth.login(payload.email, payload.password)
    set_auth_cookies(response, tokens)
    return AuthResponse(user=UserPublic.model_validate(user))


@router.post("/refresh", response_model=AuthResponse)
def refresh(
    request: Request,
    response: Response,
    services: Services = Depends(get_services),
) -> AuthResponse:
    raw_token = request.cookies.get(settings.refresh_cookie_name)
    if not raw_token:
        raise AuthenticationError("Missing refresh token")
    user, tokens = services.auth.refresh(raw_token)
    set_auth_cookies(response, tokens)
    return AuthResponse(user=UserPublic.model_validate(user))


@router.post("/logout", response_model=MessageResponse)
def logout(
    request: Request,
    response: Response,
    services: Services = Depends(get_services),
) -> MessageResponse:
    services.auth.logout(request.cookies.get(settings.refresh_cookie_name) or "")
    clear_auth_cookies(response)
    return MessageResponse(message="Logged out")


@router.get("/me", response_model=UserPublic)
def me(user: User = Depends(get_current_user)) -> UserPublic:
    return UserPublic.model_validate(user)
