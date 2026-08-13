"""Auth cookie lifecycle: register, login, refresh rotation, logout."""

from __future__ import annotations

DEMO_EMAIL = "demo@duolingo.app"
DEMO_PASSWORD = "password123"


def test_register_sets_cookies_and_returns_user(client) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "newbie@example.com",
            "username": "newbie",
            "display_name": "Newbie",
            "password": "supersecret1",
            "timezone": "UTC",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["user"]["email"] == "newbie@example.com"
    assert body["user"]["display_name"] == "Newbie"
    assert "access_token" in client.cookies
    assert "refresh_token" in client.cookies


def test_register_rejects_duplicate_email(client) -> None:
    payload = {
        "email": DEMO_EMAIL,
        "username": "someone_else",
        "password": "supersecret1",
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "conflict"


def test_login_success_and_me(client) -> None:
    response = client.post(
        "/api/v1/auth/login", json={"email": DEMO_EMAIL, "password": DEMO_PASSWORD}
    )
    assert response.status_code == 200
    assert "access_token" in client.cookies

    me = client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == DEMO_EMAIL


def test_login_wrong_password_is_401_without_user_enumeration(client) -> None:
    bad = client.post("/api/v1/auth/login", json={"email": DEMO_EMAIL, "password": "wrong"})
    missing = client.post(
        "/api/v1/auth/login", json={"email": "nobody@example.com", "password": "wrong"}
    )
    assert bad.status_code == 401
    assert missing.status_code == 401
    assert bad.json() == missing.json()


def test_me_without_auth_is_401(client) -> None:
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthenticated"


def test_refresh_rotates_session(client) -> None:
    client.post("/api/v1/auth/login", json={"email": DEMO_EMAIL, "password": DEMO_PASSWORD})
    old_refresh = client.cookies["refresh_token"]

    response = client.post("/api/v1/auth/refresh")
    assert response.status_code == 200
    new_refresh = client.cookies["refresh_token"]
    assert new_refresh != old_refresh

    # The rotated token must not be usable again.
    client.cookies.set("refresh_token", old_refresh)
    stale = client.post("/api/v1/auth/refresh")
    assert stale.status_code == 401


def test_logout_clears_cookies(client) -> None:
    client.post("/api/v1/auth/login", json={"email": DEMO_EMAIL, "password": DEMO_PASSWORD})
    response = client.post("/api/v1/auth/logout")
    assert response.status_code == 200
    assert "access_token" not in client.cookies
    assert "refresh_token" not in client.cookies
    assert client.get("/api/v1/auth/me").status_code == 401
