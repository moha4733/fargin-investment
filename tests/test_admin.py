from pathlib import Path
from threading import Thread
from unittest.mock import patch

import httpx
import pytest
from streamlit.testing.v1 import AppTest
from werkzeug.serving import make_server

from backend import create_app
from backend.db import get_db
from backend.services.auth_service import register_user
from frontend import api_client


@pytest.fixture
def app(tmp_path):
    # Alle konti og henvendelser her findes kun i testdatabasen.
    app = create_app()
    app.config.update(TESTING=True, DATABASE=str(tmp_path / "admin.sqlite"))
    assert app.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    with app.app_context():
        admin = register_user("JM", "admin@example.com", "TestPassword123!")
        investor = register_user("Investor", "investor@example.com", "TestPassword123!")
        db = get_db()
        db.execute(
            "UPDATE bruger SET rolle = 'admin' WHERE bruger_id = ?", (admin.bruger_id,)
        )
        db.execute(
            "INSERT INTO henvendelse (bruger_id, projekt_id) VALUES (?, 5)",
            (investor.bruger_id,),
        )
        db.commit()
    return app


def login(app, email):
    client = app.test_client()
    assert (
        client.post(
            "/api/auth/login", json={"email": email, "password": "TestPassword123!"}
        ).status_code
        == 200
    )
    return client


@pytest.fixture
def admin(app):
    return login(app, "admin@example.com")


ROUTES = [
    ("GET", "/api/admin/inquiries", None),
    ("PATCH", "/api/admin/inquiries/1", {"status": "kontaktet"}),
    ("PATCH", "/api/admin/projects/5/places", {"optagede_pladser": 6}),
]


@pytest.mark.parametrize("method,url,data", ROUTES)
def test_admin_required(app, method, url, data):
    assert app.test_client().open(url, method=method, json=data).status_code == 401
    investor = login(app, "investor@example.com")
    assert investor.open(url, method=method, json=data).status_code == 403
    with app.app_context():
        assert (
            get_db()
            .execute("SELECT status FROM henvendelse WHERE henvendelse_id = 1")
            .fetchone()[0]
            == "ny"
        )


@pytest.mark.parametrize("method,url,data", ROUTES)
def test_role_rechecked_on_every_request(app, admin, method, url, data):
    with app.app_context():
        db = get_db()
        db.execute(
            "UPDATE bruger SET rolle = 'investor' WHERE email = 'admin@example.com'"
        )
        db.commit()
    assert admin.open(url, method=method, json=data).status_code == 403


def test_deleted_admin_is_not_authenticated(app, admin):
    with app.app_context():
        db = get_db()
        db.execute("DELETE FROM bruger WHERE email = 'admin@example.com'")
        db.commit()
    assert admin.get("/api/admin/inquiries").status_code == 401


def test_overview(app, admin):
    response = admin.get("/api/admin/inquiries")
    assert response.status_code == 200
    data = response.json
    inquiry = data["inquiries"][0]
    assert inquiry["email"] == "investor@example.com"
    assert inquiry["navn"] == "Investor"
    assert inquiry["titel"] and inquiry["oprettet_dato"]
    assert "password_hash" not in inquiry
    assert any(p["projekt_id"] == 5 for p in data["projects"])
    with app.app_context():
        db = get_db()
        db.execute("DELETE FROM henvendelse")
        db.execute("UPDATE projekt SET status = 'lukket'")
        db.commit()
    data = admin.get("/api/admin/inquiries").json
    assert data["inquiries"] == []
    assert data["projects"]  # Projekter vises også uden henvendelser.


@pytest.mark.parametrize("status", ["ny", "kontaktet", "afsluttet"])
def test_status_does_not_change_places(app, admin, status):
    before = admin.get("/api/admin/inquiries").json["projects"]
    assert (
        admin.patch("/api/admin/inquiries/1", json={"status": status}).status_code
        == 200
    )
    data = admin.get("/api/admin/inquiries").json
    assert data["inquiries"][0]["status"] == status
    assert data["projects"] == before


@pytest.mark.parametrize("status", [None, "godkendt", [], 4])
def test_invalid_status(admin, status):
    assert (
        admin.patch("/api/admin/inquiries/1", json={"status": status}).status_code
        == 400
    )


@pytest.mark.parametrize("occupied", [-1, 999, 1.5, True, "3", None])
def test_invalid_places(admin, occupied):
    before = admin.get("/api/admin/inquiries").json["projects"]
    assert (
        admin.patch(
            "/api/admin/projects/5/places", json={"optagede_pladser": occupied}
        ).status_code
        == 400
    )
    assert admin.get("/api/admin/inquiries").json["projects"] == before


def test_valid_places_boundaries_and_inquiry_unchanged(admin):
    overview = admin.get("/api/admin/inquiries").json
    total = next(
        p["pladser_i_alt"] for p in overview["projects"] if p["projekt_id"] == 5
    )
    for value in (0, total):
        assert (
            admin.patch(
                "/api/admin/projects/5/places", json={"optagede_pladser": value}
            ).status_code
            == 200
        )
        current = admin.get("/api/admin/inquiries").json
        assert (
            next(
                p["optagede_pladser"]
                for p in current["projects"]
                if p["projekt_id"] == 5
            )
            == value
        )
        assert current["inquiries"] == overview["inquiries"]


def test_missing_items_and_bad_json(admin):
    assert (
        admin.patch("/api/admin/inquiries/999", json={"status": "ny"}).status_code
        == 404
    )
    assert (
        admin.patch(
            "/api/admin/projects/999/places", json={"optagede_pladser": 0}
        ).status_code
        == 404
    )
    for url in ("/api/admin/inquiries/1", "/api/admin/projects/5/places"):
        assert admin.patch(url, json=[]).status_code == 400
        assert (
            admin.patch(
                url, data="{broken", content_type="application/json"
            ).status_code
            == 400
        )


def test_admin_ui(app):
    # Test hele kæden: Streamlit → httpx → Flask → SQLite.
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
            view.text_input[0].set_value("admin@example.com")
            view.text_input[1].set_value("TestPassword123!")
            next(b for b in view.button if b.label == "Log ind").click().run()
            assert not view.exception
            assert any(h.value == "Administration" for h in view.header)
            assert not any(tab.label == "Opret bruger" for tab in view.tabs)
            assert not any(b.label == "Test forbindelse" for b in view.button)
            assert {"Investorpladser", "Investorhenvendelser"} <= {
                h.value for h in view.subheader
            }
            assert len(view.number_input) == 1
            with app.app_context():
                totals = (
                    get_db()
                    .execute(
                        "SELECT SUM(pladser_i_alt), SUM(optagede_pladser) FROM projekt"
                    )
                    .fetchone()
                )
            assert [int(metric.value) for metric in view.metric[:3]] == [
                totals[0],
                totals[1],
                totals[0] - totals[1],
            ]
            # Admin kan se projekter, men får ikke investorens interesseformular.
            view.radio(key="admin_navigation").set_value("Projekter").run()
            view.button(key="se-projekt-5").click().run()
            assert not view.exception
            assert not any(b.label == "Send henvendelse" for b in view.button)
            assert not any(
                h.value == "Bed om at blive kontaktet" for h in view.subheader
            )
            view.radio(key="admin_navigation").set_value("Administration").run()

            next(
                box for box in view.selectbox if box.label == "Opfølgningsstatus"
            ).select("kontaktet")
            next(b for b in view.button if b.label == "Gem status").click().run()
            assert not view.exception
            assert any(s.value == "Ændringen er gemt." for s in view.success)
            view.number_input[0].set_value(0)
            next(b for b in view.button if b.label == "Gem pladser").click().run()
            assert not view.exception
            with app.app_context():
                db = get_db()
                assert (
                    db.execute(
                        "SELECT status FROM henvendelse WHERE henvendelse_id = 1"
                    ).fetchone()[0]
                    == "kontaktet"
                )
                assert (
                    db.execute(
                        "SELECT optagede_pladser FROM projekt WHERE projekt_id = 5"
                    ).fetchone()[0]
                    == 0
                )
            # Netværksfejl må ikke vise en falsk succes eller gamle henvendelser.
            with patch(
                "frontend.views.admin.get_admin_overview",
                side_effect=httpx.ConnectError("offline"),
            ):
                view.run()
                assert not view.exception
                assert any("Forbindelsen fejlede" in e.value for e in view.error)
                assert len(view.selectbox) == 0
            with app.app_context():
                db = get_db()
                db.execute(
                    "UPDATE bruger SET rolle = 'investor' WHERE email = 'admin@example.com'"
                )
                db.commit()
            view.run()
            assert not any(h.value == "Administration" for h in view.header)
    finally:
        if view is not None:
            view.session_state.api_client.close()
        server.shutdown()
        server.server_close()
        thread.join()
