import pytest
from werkzeug.security import check_password_hash

from backend import create_app
from backend.db import get_db
from backend.repositories.user_repository import get_user_by_email
from backend.services.auth_service import register_user


@pytest.fixture
def app(tmp_path):
    # Brug en separat database, så testene ikke ændrer vores egne data.
    app = create_app()
    app.config.update(TESTING=True, DATABASE=str(tmp_path / "auth.sqlite"))
    result = app.test_cli_runner().invoke(args=["init-db"])
    assert result.exit_code == 0, result.output
    return app


def test_register_user(app):
    with app.app_context():
        user = register_user(" Test ", " TEST@example.com ", "TestPassword123!")
        assert isinstance(user.bruger_id, int)
        assert user.navn == "Test"
        assert user.email == "test@example.com"
        assert user.telefon is None
        assert user.rolle == "investor"
        assert user.password_hash != "TestPassword123!"
        assert check_password_hash(user.password_hash, "TestPassword123!")
    # En ny forbindelse skal også kunne finde den gemte bruger.
    with app.app_context():
        saved = get_user_by_email("test@example.com")
        assert saved.bruger_id == user.bruger_id
        assert saved.password_hash == user.password_hash


@pytest.mark.parametrize(
    "telefon, expected", [(" +45 12345678 ", "+45 12345678"), (" ", None)]
)
def test_optional_phone(app, telefon, expected):
    with app.app_context():
        user = register_user("Test", "test@example.com", "TestPassword123!", telefon)
        assert user.telefon == expected


@pytest.mark.parametrize(
    "field, value",
    [
        ("navn", None),
        ("navn", " "),
        ("navn", 42),
        ("email", None),
        ("email", "invalid"),
        ("email", "@example.com"),
        ("email", "test@"),
        ("email", "test@@example.com"),
        ("email", "a b@example.com"),
        ("password", None),
        ("password", "kort"),
        ("password", "        "),
        ("telefon", 12345678),
    ],
)
def test_invalid_input_is_not_saved(app, field, value):
    data = {"navn": "Test", "email": "test@example.com", "password": "TestPassword123!"}
    data[field] = value
    with app.app_context():
        with pytest.raises(ValueError):
            register_user(**data)
        assert get_db().execute("SELECT COUNT(*) FROM bruger").fetchone()[0] == 0


def test_duplicate_email(app):
    with app.app_context():
        register_user("Test", "test@example.com", "TestPassword123!")
        with pytest.raises(ValueError, match="allerede registreret"):
            register_user("Anden", " TEST@example.com ", "OtherPassword123!")
        assert get_db().execute("SELECT COUNT(*) FROM bruger").fetchone()[0] == 1
