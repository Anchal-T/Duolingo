"""Leaderboard read model: weekly XP league from the ledger."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.clock import Clock
from app.core.league import week_bounds
from app.models.gamification import UserStats, XpEvent
from app.models.user import User
from app.schemas.gamification import LeaderboardEntry, LeaderboardResponse, LeagueZone

TOP_N = 10
LEAGUE_NAME = "Ruby League"


def _zone(rank: int, size: int) -> LeagueZone:
    if rank <= 3:
        return "promotion"
    if size <= 3:
        return "safe"
    demote_from = max(4, size - 2)
    if rank >= demote_from:
        return "demotion"
    return "safe"


class LeaderboardQuery:
    def __init__(self, session: Session, clock: Clock) -> None:
        self._session = session
        self._clock = clock

    def get_leaderboard(self, user_id: int, limit: int = TOP_N) -> LeaderboardResponse:
        period_start, period_end = week_bounds(self._clock.now())
        weekly_rows = self._session.execute(
            select(XpEvent.user_id, func.coalesce(func.sum(XpEvent.amount), 0))
            .where(XpEvent.created_at >= period_start, XpEvent.created_at < period_end)
            .group_by(XpEvent.user_id)
        ).all()
        weekly_xp = {row[0]: int(row[1]) for row in weekly_rows}

        users = self._session.execute(
            select(User, UserStats).join(UserStats, UserStats.user_id == User.id)
        ).all()
        ranked = sorted(
            users,
            key=lambda pair: (-weekly_xp.get(pair[0].id, 0), pair[0].username),
        )

        entries: list[LeaderboardEntry] = []
        my_entry: LeaderboardEntry | None = None
        board_size = len(ranked)
        for index, (user, stats) in enumerate(ranked):
            entry = LeaderboardEntry(
                rank=index + 1,
                user_id=user.id,
                username=user.username,
                display_name=user.display_name,
                weekly_xp=weekly_xp.get(user.id, 0),
                total_xp=stats.xp,
                current_streak=stats.current_streak,
                is_me=user.id == user_id,
                zone=_zone(index + 1, board_size),
            )
            if entry.is_me:
                my_entry = entry
            if len(entries) < limit:
                entries.append(entry)

        if my_entry is not None and not any(entry.is_me for entry in entries):
            entries.append(my_entry)

        return LeaderboardResponse(
            league_name=LEAGUE_NAME,
            period_start=period_start,
            period_end=period_end,
            entries=entries,
        )
