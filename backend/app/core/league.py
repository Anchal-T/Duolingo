"""UTC Monday–Monday league window."""

from __future__ import annotations

import datetime as dt


def week_bounds(now: dt.datetime) -> tuple[dt.datetime, dt.datetime]:
    """Return [monday 00:00 UTC, next monday 00:00 UTC) containing ``now``."""
    utc = now.astimezone(dt.UTC)
    monday = utc.date() - dt.timedelta(days=utc.weekday())
    start = dt.datetime.combine(monday, dt.time.min, tzinfo=dt.UTC)
    return start, start + dt.timedelta(days=7)
