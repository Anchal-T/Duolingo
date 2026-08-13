"""Test fixtures.

Every test runs against its own temporary SQLite file. Environment variables
are set before importing the application so the engine/session factories bind
to the temp database; seeding is explicit per fixture (lifespan is skipped by
not using TestClient as a context manager).
"""

from __future__ import annotations

import datetime as dt
import os
import tempfile
from collections.abc import Generator

import pytest

_tmpdir = tempfile.mkdtemp(prefix="duolingo-tests-")
os.environ["DUOLINGO_DATABASE_URL"] = f"sqlite:///{_tmpdir}/test.db"
os.environ["DUOLINGO_AUTO_SEED"] = "false"
os.environ["DUOLINGO_SECRET_KEY"] = "test-secret-key-0123456789abcdef0123456789"

import app.models  # noqa: E402, F401  - register models before create_all
from app.db.base import Base  # noqa: E402
from app.db.session import SessionLocal, engine  # noqa: E402
from app.main import create_app  # noqa: E402
from app.seed.seeder import run_seed  # noqa: E402


@pytest.fixture(autouse=True)
def database() -> Generator[None, None, None]:
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    run_seed()
    yield


@pytest.fixture()
def db() -> Generator:
    with SessionLocal() as session:
        yield session


@pytest.fixture()
def client():
    # Not used as a context manager, so the app lifespan (migrations + seed)
    # is skipped; the session-scoped `database` fixture owns schema + seed.
    return __import__("fastapi.testclient", fromlist=["TestClient"]).TestClient(create_app())


class FakeClock:
    """Deterministic clock for gamification unit tests."""

    def __init__(self, start: dt.datetime | None = None) -> None:
        self._now = start or dt.datetime(2026, 1, 10, 12, 0, tzinfo=dt.UTC)

    def now(self) -> dt.datetime:
        return self._now

    def set_now(self, value: dt.datetime) -> None:
        self._now = value

    def advance(self, **delta: int) -> None:
        self._now += dt.timedelta(**delta)


@pytest.fixture()
def fake_clock() -> FakeClock:
    return FakeClock()


DEMO_EMAIL = "demo@duolingo.app"
DEMO_PASSWORD = "password123"


@pytest.fixture()
def logged_in_client(client):
    response = client.post(
        "/api/v1/auth/login", json={"email": DEMO_EMAIL, "password": DEMO_PASSWORD}
    )
    assert response.status_code == 200
    return client
