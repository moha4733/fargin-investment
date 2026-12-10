from unittest.mock import patch

import pytest
from werkzeug.security import check_password_hash

from backend import create_app
from backend.db import get_db
from backend.models.user import User
from backend.repositories.user_repository import create_user


@pytest.fixture
def app(tmp_path):
    # Testene bruger deres egen database.
    app = create_app()
    app.config.update(TESTING=True, DATABASE=str(tmp_path / "auth.sqlite"))
    result = app.test_cli_runner().invoke(args=["init-db"])
    assert result.exit_code == 0, result.output
    return app


def test_registration(app):
    response = app.test_client().post(
        "/api/auth/register",
        json={
            "navn": "Test",
            "email": "test@example.com",
            "password": "TestPassword123!",
            "rolle": "admin",
            "bruger_id": 999,
        },
    )
    assert response.status_code == 201
    assert response.json["user"] == {
        "navn": "Test",
        "email": "test@example.com",
        "rolle": "investor",
    }
    with app.app_context():
        user = get_db().execute("SELECT * FROM bruger").fetchone()
        assert user["bruger_id"] != 999
        assert user["rolle"] == "investor"
        assert check_password_hash(user["password_hash"], "TestPassword123!")


@pytest.mark.parametrize("data", [None, [], "tekst", {}, {"navn": "Test"}])
def test_invalid_input(app, data):
    response = app.test_client().post("/api/auth/register", json=data)
    assert response.status_code == 400
    assert "error" in response.json
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM bruger").fetchone()[0] == 0


def test_malformed_json(app):
    response = app.test_client().post(
        "/api/auth/register", data="{broken", content_type="application/json"
    )
    assert response.status_code == 400
    assert response.is_json


def test_duplicate_email(app):
    client = app.test_client()
    data = {"navn": "Test", "email": "test@example.com", "password": "TestPassword123!"}
    assert client.post("/api/auth/register", json=data).status_code == 201
    assert client.post("/api/auth/register", json=data).status_code == 409


def test_duplicate_after_initial_lookup(app):
    # Simulér, at e-mailen bliver optaget mellem opslag og indsættelse.
    with app.app_context():
        create_user(User("Test", "test@example.com", "test-hash"))
    from backend.repositories.user_repository import get_user_by_email

    calls = 0

    def lookup(email):
        nonlocal calls
        calls += 1
        return None if calls == 1 else get_user_by_email(email)

    with patch("backend.services.auth_service.get_user_by_email", side_effect=lookup):
        response = app.test_client().post(
            "/api/auth/register",
            json={
                "navn": "Test",
                "email": "test@example.com",
                "password": "TestPassword123!",
            },
        )
    assert response.status_code == 409


def register_test_user(client):
    response = client.post(
        "/api/auth/register",
        json={
            "navn": "Test",
            "email": "test@example.com",
            "password": "TestPassword123!",
        },
    )
    assert response.status_code == 201


def test_login_me_logout(app):
    client = app.test_client()
    register_test_user(client)
    assert client.get("/api/auth/me").status_code == 401
    response = client.post(
        "/api/auth/login",
        json={"email": " TEST@example.com ", "password": "TestPassword123!"},
    )
    assert response.status_code == 200
    assert set(response.json["user"]) == {"navn", "email", "rolle"}
    cookie = response.headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie
    with client.session_transaction() as state:
        assert set(state) == {"bruger_id"}
    assert client.get("/api/auth/me").json["user"]["email"] == "test@example.com"
    # En anden klient må ikke få adgang til vores session.
    assert app.test_client().get("/api/auth/me").status_code == 401
    assert client.post("/api/auth/logout").status_code == 200
    assert client.get("/api/auth/me").status_code == 401
    assert client.post("/api/auth/logout").status_code == 401


@pytest.mark.parametrize(
    "email,password",
    [("test@example.com", "forkert"), ("missing@example.com", "TestPassword123!")],
)
def test_wrong_login(app, email, password):
    client = app.test_client()
    register_test_user(client)
    response = client.post(
        "/api/auth/login", json={"email": email, "password": password}
    )
    assert response.status_code == 401
    assert response.json == {"error": "Forkert e-mail eller password."}
    assert client.get("/api/auth/me").status_code == 401


@pytest.mark.parametrize(
    "data",
    [
        None,
        [],
        {},
        {"email": 123, "password": "test"},
        {"email": "test@example.com", "password": None},
    ],
)
def test_invalid_login(app, data):
    assert app.test_client().post("/api/auth/login", json=data).status_code == 400


def test_deleted_user_and_updated_role(app):
    client = app.test_client()
    register_test_user(client)
    client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "TestPassword123!"},
    )
    with app.app_context():
        db = get_db()
        db.execute("UPDATE bruger SET rolle = 'admin'")
        db.commit()
    assert client.get("/api/auth/me").json["user"]["rolle"] == "admin"
    with app.app_context():
        db = get_db()
        db.execute("DELETE FROM bruger")
        db.commit()
    assert client.get("/api/auth/me").status_code == 401


def test_tampered_session(app):
    client = app.test_client()
    client.set_cookie("session", "forged-cookie")
    assert client.get("/api/auth/me").status_code == 401
