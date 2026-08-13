"""Leaderboard read model: top learners by total XP."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.gamification import UserStats
from app.models.user import User
from app.schemas.gamification import LeaderboardEntry, LeaderboardResponse
from app.services.gamification_service import get_user_stats

TOP_N = 10


class LeaderboardQuery:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_leaderboard(self, user_id: int, limit: int = TOP_N) -> LeaderboardResponse:
        rows = self._session.execute(
            select(User, UserStats)
            .join(UserStats, UserStats.user_id == User.id)
            .order_by(UserStats.xp.desc(), User.username.asc())
            .limit(limit)
        ).all()

        entries = [
            LeaderboardEntry(
                rank=index + 1,
                user_id=user.id,
                username=user.username,
                display_name=user.display_name,
                total_xp=stats.xp,
                current_streak=stats.current_streak,
                is_me=user.id == user_id,
            )
            for index, (user, stats) in enumerate(rows)
        ]

        if not any(entry.is_me for entry in entries):
            stats = get_user_stats(self._session, user_id)
            if stats is not None:
                ahead = self._session.scalar(
                    select(func.count()).select_from(UserStats).where(UserStats.xp > stats.xp)
                )
                user = self._session.get(User, user_id)
                if user is not None:
                    entries.append(
                        LeaderboardEntry(
                            rank=int(ahead or 0) + 1,
                            user_id=user.id,
                            username=user.username,
                            display_name=user.display_name,
                            total_xp=stats.xp,
                            current_streak=stats.current_streak,
                            is_me=True,
                        )
                    )
                    entries.sort(key=lambda e: e.rank)

        return LeaderboardResponse(entries=entries)
