import sqlite3
from pathlib import Path
from threading import Thread
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest
from werkzeug.serving import make_server

from backend import create_app
from backend.db import get_db
from backend.repositories.inquiry_repository import create_inquiry
from backend.services.auth_service import register_user
from frontend import api_client


@pytest.fixture
def app(tmp_path):
    app = create_app()
    app.config.update(TESTING=True, DATABASE=str(tmp_path / "inquiries.sqlite"))
    assert app.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    with app.app_context():
        register_user("Investor", "investor@example.com", "TestPassword123!")
        register_user("Anden", "other@example.com", "TestPassword123!")
    return app


@pytest.fixture
def client(app):
    client = app.test_client()
    assert (
        client.post(
            "/api/auth/login",
            json={"email": "investor@example.com", "password": "TestPassword123!"},
        ).status_code
        == 200
    )
    return client


def payload(**changes):
    data = {"projekt_id": 5, "navn": "Nyt navn", "email": "investor@example.com"}
    data.update(changes)
    return data


def test_save_confirmation_and_no_reserved_place(app, client):
    with app.app_context():
        before = (
            get_db()
            .execute("SELECT optagede_pladser FROM projekt WHERE projekt_id = 5")
            .fetchone()[0]
        )
    response = client.post(
        "/api/inquiries", json=payload(bruger_id=2, telefon=" +45 12345678 ")
    )
    assert response.status_code == 201
    assert "uforpligtende" in response.json["message"]
    with app.app_context():
        db = get_db()
        inquiry = db.execute("SELECT * FROM henvendelse").fetchone()
        assert inquiry["bruger_id"] == 1  # Klientens falske bruger-id ignoreres.
        assert inquiry["status"] == "ny"
        assert inquiry["oprettet_dato"]
        assert inquiry["henvendelse_id"] == response.json["henvendelse_id"]
        assert (
            db.execute(
                "SELECT optagede_pladser FROM projekt WHERE projekt_id = 5"
            ).fetchone()[0]
            == before
        )
        user = db.execute("SELECT * FROM bruger WHERE bruger_id = 1").fetchone()
        assert user["navn"] == "Nyt navn"
        assert user["telefon"] == "+45 12345678"
        assert user["rolle"] == "investor"


def test_duplicate_does_not_change_profile(app, client):
    assert client.post("/api/inquiries", json=payload()).status_code == 201
    assert (
        client.post("/api/inquiries", json=payload(navn="Forkert ændring")).status_code
        == 409
    )
    with app.app_context():
        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM henvendelse").fetchone()[0] == 1
        assert (
            db.execute("SELECT navn FROM bruger WHERE bruger_id = 1").fetchone()[0]
            == "Nyt navn"
        )
        # Selv en dublet direkte i repositoryet skal rulle profilændringen tilbage.
        with pytest.raises(sqlite3.IntegrityError):
            create_inquiry(1, 5, "Forkert", "investor@example.com", None)
        assert (
            db.execute("SELECT navn FROM bruger WHERE bruger_id = 1").fetchone()[0]
            == "Nyt navn"
        )


@pytest.mark.parametrize(
    "changes",
    [
        {"projekt_id": True},
        {"projekt_id": "1"},
        {"projekt_id": 0},
        {"navn": " "},
        {"navn": None},
        {"email": "ugyldig"},
        {"email": "@test"},
        {"email": None},
        {"telefon": 1234},
    ],
)
def test_invalid_input(app, client, changes):
    assert client.post("/api/inquiries", json=payload(**changes)).status_code == 400
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM henvendelse").fetchone()[0] == 0


def test_json_and_login(app):
    assert app.test_client().post("/api/inquiries", json=payload()).status_code == 401


def test_invalid_json(client):
    assert client.post("/api/inquiries", json=[]).status_code == 400
    assert (
        client.post(
            "/api/inquiries", data="{", content_type="application/json"
        ).status_code
        == 400
    )


def test_unavailable_project(app, client):
    assert (
        client.post("/api/inquiries", json=payload(projekt_id=999)).status_code == 404
    )
    with app.app_context():
        db = get_db()
        db.execute("UPDATE projekt SET status = 'lukket' WHERE projekt_id = 5")
        db.commit()
    assert client.post("/api/inquiries", json=payload()).status_code == 404


def test_other_users_email(app, client):
    assert (
        client.post(
            "/api/inquiries", json=payload(email="other@example.com")
        ).status_code
        == 409
    )
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM henvendelse").fetchone()[0] == 0


def test_form_full_flow(app):
    # En rigtig HTTP-forbindelse tester Streamlit → Flask → SQLite.
    server = make_server("127.0.0.1", 0, app)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    view = None
    try:
        with patch.object(
            api_client, "API_URL", f"http://127.0.0.1:{server.server_port}"
        ):
            view = AppTest.from_file(
                Path(__file__).resolve().parents[1] / "frontend/main.py"
            ).run()
            view.text_input[0].set_value("investor@example.com")
            view.text_input[1].set_value("TestPassword123!")
            next(b for b in view.button if b.label == "Log ind").click().run()
            view.button(key="se-projekt-5").click().run(timeout=10)
            assert not view.exception
            assert any(s.value == "Bed om at blive kontaktet" for s in view.subheader)
            next(b for b in view.button if b.label == "Send henvendelse").click().run()
            assert not view.exception
            assert any("Din henvendelse er gemt" in s.value for s in view.success)
            next(b for b in view.button if b.label == "Send henvendelse").click().run()
            assert any("allerede sendt" in e.value for e in view.error)
        with app.app_context():
            assert (
                get_db().execute("SELECT COUNT(*) FROM henvendelse").fetchone()[0] == 1
            )
    finally:
        if view is not None:
            view.session_state.api_client.close()
        server.shutdown()
        server.server_close()
        thread.join()
