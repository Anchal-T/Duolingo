"""Versioned API router aggregating every route module."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.routes import attempts, auth, courses, hearts, leaderboard, lessons, profile

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(courses.router)
api_router.include_router(lessons.router)
api_router.include_router(attempts.router)
api_router.include_router(profile.router)
api_router.include_router(leaderboard.router)
api_router.include_router(hearts.router)
