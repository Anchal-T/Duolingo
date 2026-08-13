"""Database engine and session management.

SQLite is configured with foreign keys enabled, WAL journal mode, and a busy
timeout so concurrent writers serialize instead of failing immediately. The
backend must run as a single persistent process (never serverless/scale-out).
"""

from __future__ import annotations

from collections.abc import Generator
from pathlib import Path
from typing import Any

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings


def _sqlite_path(url: str) -> Path | None:
    """Return the filesystem path for a sqlite URL, if it is file-backed."""
    if not url.startswith("sqlite:///"):
        return None
    raw = url.removeprefix("sqlite:///")
    # Absolute paths start with four slashes (sqlite:////abs/path).
    if raw.startswith("/"):
        return Path(raw)
    return Path.cwd() / raw


@event.listens_for(Engine, "connect")
def _set_sqlite_pragma(dbapi_connection: Any, _connection_record: Any) -> None:
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA busy_timeout=5000")
    cursor.close()


def create_engine_from_url(url: str) -> Engine:
    path = _sqlite_path(url)
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
    return create_engine(
        url,
        connect_args={"check_same_thread": False} if url.startswith("sqlite") else {},
        # SQLite serializes writes; keep statements simple and rely on the
        # database for atomicity rather than explicit row locks.
        pool_pre_ping=True,
    )


engine = create_engine_from_url(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_session() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a session with transactional semantics."""
    with SessionLocal() as session:
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
