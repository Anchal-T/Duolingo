"""Injectable time source.

All date-sensitive gamification logic (streaks, daily activity, heart
regeneration) depends on the ``Clock`` protocol so tests can drive time
deterministically.
"""

from __future__ import annotations

import datetime as dt
from typing import Protocol


class Clock(Protocol):
    def now(self) -> dt.datetime:
        """Return the current UTC-aware datetime."""
        ...


class SystemClock:
    """Real clock used in production."""

    def now(self) -> dt.datetime:
        return dt.datetime.now(dt.UTC)
