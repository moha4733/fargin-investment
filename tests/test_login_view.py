from pathlib import Path
from threading import Thread
from unittest.mock import patch

import httpx
import pytest
from streamlit.testing.v1 import AppTest
from werkzeug.serving import make_server

from backend import create_app
from backend.services.auth_service import register_user
from frontend import api_client


@pytest.fixture
def server_url(tmp_path):
    # Start en rigtig Flask-server med en midlertidig database.
    app = create_app()
    app.config.update(TESTING=True, DATABASE=str(tmp_path / "login.sqlite"))
    assert app.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    with app.app_context():
        register_user("Test Investor", "test@example.com", "TestPassword123!")
    server = make_server("127.0.0.1", 0, app)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def submit(app, email, password):
    app.text_input[0].set_value(email)
    app.text_input[1].set_value(password)
    app.button[0].click().run()
    assert not app.exception


def test_login_form_with_real_backend(server_url):
    with patch.object(api_client, "API_URL", server_url):
        app = AppTest.from_file(
            Path(__file__).resolve().parents[1] / "frontend/main.py"
        ).run()
        other = AppTest.from_file(
            Path(__file__).resolve().parents[1] / "frontend/main.py"
        ).run()
        client = app.session_state.api_client
        other_client = other.session_state.api_client
        try:
            assert not app.header
            submit(app, "test@example.com", "TestPassword123!")
            assert any("Test Investor" in item.value for item in app.caption)
            assert not any(tab.label == "Opret bruger" for tab in app.tabs)
            assert not any(button.label == "Test forbindelse" for button in app.button)
            assert "Åbne projekter" in [heading.value for heading in app.header]
            assert any("6 af 10" in item.value for item in app.markdown)
            assert not other.header
            app.button(key="se-projekt-5").click().run()
            assert not app.exception
            detaljer = [item.value for item in app.markdown]
            assert any(
                "Fra slidt murstensejendom til moderne byhus" in tekst
                for tekst in detaljer
            )
            assert any("seks ejerlejligheder" in tekst for tekst in detaljer)
            assert any("4,2 % om året" in tekst for tekst in detaljer)
            next(
                button
                for button in app.button
                if button.label == "Tilbage til projekter"
            ).click().run()
            assert not app.exception
            assert "Åbne projekter" in [heading.value for heading in app.header]
            # Samme klient kan bruge cookien til at hente aktuel bruger.
            assert client.get(f"{server_url}/api/auth/me").status_code == 200
            assert other_client.get(f"{server_url}/api/auth/me").status_code == 401
            app.run()
            assert app.session_state.api_client is client
            assert any("Test Investor" in item.value for item in app.caption)
            next(
                button for button in app.button if button.label == "Log ud"
            ).click().run()
            assert "Du er logget ud" in app.success[0].value
            assert not app.header
            assert client.get(f"{server_url}/api/auth/me").status_code == 401
            submit(app, "test@example.com", "forkert")
            assert "Forkert e-mail" in app.error[0].value
            assert len(app.success) == 0
            assert client.get(f"{server_url}/api/auth/me").status_code == 401
        finally:
            client.close()
            other_client.close()


@pytest.mark.parametrize(
    "project_id, by, titel, beskrivelse, afkast, antal_billeder",
    [
        (
            5,
            "Esbjerg",
            "Fra slidt murstensejendom til moderne byhus",
            "seks ejerlejligheder",
            "4,2 %",
            3,
        ),
        (
            6,
            "Aarhus",
            "Byliv ved åen i hjertet af Aarhus",
            "Ti ejerlejligheder",
            "3,8 %",
            6,
        ),
        (7, "Roskilde", "Boliger ved Roskilde Fjord", "Ni rummelige", "4,0 %", 3),
        (
            8,
            "Odense",
            "Klassisk bygård i Odense centrum",
            "otte ejerlejligheder",
            "4,3 %",
            3,
        ),
        (
            9,
            "København",
            "Klassisk Amager-karré tæt på strand og metro",
            "Tolv ejerlejligheder",
            "3,5 %",
            3,
        ),
        (
            10,
            "Silkeborg",
            "Nybyggeri med gavlhuse i Silkeborg",
            "Syv nye boliger",
            "4,5 %",
            3,
        ),
    ],
)
def test_seed_project_details(
    server_url, project_id, by, titel, beskrivelse, afkast, antal_billeder
):
    with patch.object(api_client, "API_URL", server_url):
        app = AppTest.from_file(
            Path(__file__).resolve().parents[1] / "frontend/main.py"
        ).run()
        try:
            submit(app, "test@example.com", "TestPassword123!")
            projektknapper = {
                button.key
                for button in app.button
                if button.label.startswith("Se projekt")
            }
            assert projektknapper == {f"se-projekt-{id_}" for id_ in range(5, 11)}
            assert len(app.image) == len(projektknapper)
            app.button(key=f"se-projekt-{project_id}").click().run(timeout=10)
            assert not app.exception
            detaljer = [item.value for item in app.markdown]
            assert any(titel in tekst for tekst in detaljer)
            assert any(f'"fi-chip">{by}<' in tekst for tekst in detaljer)
            assert any(beskrivelse in tekst for tekst in detaljer)
            assert any(f"{afkast} om året" in tekst for tekst in detaljer)
            assert len(app.image) == antal_billeder
            if project_id in (6, 7, 8, 9):
                assert app.image[1].captions == [
                    f"{by}: Visualisering af planlagt projekt"
                ]
            for billede in app.image:
                assert billede.captions[0].startswith(f"{by}:")
                assert "/media/" in billede.value[0]
        finally:
            app.session_state.api_client.close()


def test_missing_project_can_return_to_overview(server_url):
    with patch.object(api_client, "API_URL", server_url):
        app = AppTest.from_file(
            Path(__file__).resolve().parents[1] / "frontend/main.py"
        ).run()
        try:
            submit(app, "test@example.com", "TestPassword123!")
            app.session_state["valgt_projekt_id"] = 99999
            app.run()
            assert not app.exception
            assert app.error[0].value == "Projektet er ikke længere tilgængeligt."

            next(
                button
                for button in app.button
                if button.label == "Tilbage til projekter"
            ).click().run()
            assert not app.exception
            assert "Åbne projekter" in [heading.value for heading in app.header]
        finally:
            app.session_state.api_client.close()


def test_empty_input():
    app = AppTest.from_file(
        Path(__file__).resolve().parents[1] / "frontend/main.py"
    ).run()
    try:
        with patch("frontend.views.login.login") as login:
            submit(app, "", "")
            login.assert_not_called()
            assert "Udfyld" in app.error[0].value
    finally:
        app.session_state.api_client.close()


def test_backend_unavailable():
    app = AppTest.from_file(
        Path(__file__).resolve().parents[1] / "frontend/main.py"
    ).run()
    try:
        with patch(
            "frontend.views.login.login", side_effect=httpx.ConnectError("offline")
        ):
            submit(app, "test@example.com", "TestPassword123!")
            assert "Kan ikke kontakte" in app.error[0].value
    finally:
        app.session_state.api_client.close()


def submit_registration(
    app, email="new@example.com", password="TestPassword123!", navn="Ny Investor"
):
    app.text_input(key="register_navn").set_value(navn)
    app.text_input(key="register_email").set_value(email)
    app.text_input(key="register_password").set_value(password)
    next(
        button for button in app.button if button.label == "Opret bruger"
    ).click().run()
    assert not app.exception


def test_register_form_and_login(server_url):
    # Hele forløbet går fra Streamlit gennem httpx til en rigtig Flask-server.
    with patch.object(api_client, "API_URL", server_url):
        app = AppTest.from_file(
            Path(__file__).resolve().parents[1] / "frontend/main.py"
        ).run()
        try:
            submit_registration(app)
            assert "Din bruger er oprettet" in app.success[0].value
            submit_registration(app)
            assert "allerede registreret" in app.error[0].value
            submit(app, "new@example.com", "TestPassword123!")
            assert any("Ny Investor" in item.value for item in app.caption)
            response = app.session_state.api_client.get(f"{server_url}/api/auth/me")
            assert response.status_code == 200
            assert response.json()["user"]["telefon"] is None
        finally:
            app.session_state.api_client.close()


@pytest.mark.parametrize(
    "navn,password,message",
    [
        ("", "TestPassword123!", "Udfyld"),
        ("Test", "kort", "mindst 8 tegn"),
    ],
)
def test_registration_validation(navn, password, message):
    app = AppTest.from_file(
        Path(__file__).resolve().parents[1] / "frontend/main.py"
    ).run()
    try:
        with patch("frontend.views.register.register") as register:
            submit_registration(app, navn=navn, password=password)
            register.assert_not_called()
            assert message in app.error[0].value
    finally:
        app.session_state.api_client.close()


def test_registration_bad_email(server_url):
    with patch.object(api_client, "API_URL", server_url):
        app = AppTest.from_file(
            Path(__file__).resolve().parents[1] / "frontend/main.py"
        ).run()
        try:
            submit_registration(app, email="ugyldig")
            assert "e-mailens format" in app.error[0].value
        finally:
            app.session_state.api_client.close()


def test_registration_offline():
    app = AppTest.from_file(
        Path(__file__).resolve().parents[1] / "frontend/main.py"
    ).run()
    try:
        with patch(
            "frontend.views.register.register",
            side_effect=httpx.ConnectError("offline"),
        ):
            submit_registration(app)
            assert "Kan ikke kontakte" in app.error[0].value
    finally:
        app.session_state.api_client.close()


def test_invalid_session_returns_to_login(server_url):
    with patch.object(api_client, "API_URL", server_url):
        app = AppTest.from_file(
            Path(__file__).resolve().parents[1] / "frontend/main.py"
        ).run()
        client = app.session_state.api_client
        try:
            submit(app, "test@example.com", "TestPassword123!")
            client.cookies.clear()
            client.cookies.set("session", "invalid-signature")
            app.run()
            assert not app.exception
            assert "session er udløbet" in app.info[0].value
            assert not any(button.label == "Log ud" for button in app.button)
            assert any(button.label == "Log ind" for button in app.button)
            assert "user" not in app.session_state
        finally:
            client.close()


def test_me_offline_does_not_show_stale_profile(server_url):
    with patch.object(api_client, "API_URL", server_url):
        app = AppTest.from_file(
            Path(__file__).resolve().parents[1] / "frontend/main.py"
        ).run()
        client = app.session_state.api_client
        try:
            submit(app, "test@example.com", "TestPassword123!")
            with patch(
                "frontend.views.login.get_current_user",
                side_effect=httpx.ConnectError("offline"),
            ):
                app.run()
                assert not app.exception
                assert "loginstatus" in app.error[0].value
                assert "user" not in app.session_state
                assert len(app.success) == 0
            # Cookien bevares, så brugeren kan prøve igen efter netværksfejlen.
            next(
                button for button in app.button if button.label == "Prøv igen"
            ).click().run()
            assert any("Test Investor" in item.value for item in app.caption)
        finally:
            client.close()


def test_logout_failure_can_be_retried(server_url):
    with patch.object(api_client, "API_URL", server_url):
        app = AppTest.from_file(
            Path(__file__).resolve().parents[1] / "frontend/main.py"
        ).run()
        client = app.session_state.api_client
        try:
            submit(app, "test@example.com", "TestPassword123!")
            with patch(
                "frontend.views.login.logout", side_effect=httpx.ConnectError("offline")
            ):
                next(
                    button for button in app.button if button.label == "Log ud"
                ).click().run()
                assert "Kunne ikke logge ud" in app.error[0].value
                assert client.cookies
            next(
                button for button in app.button if button.label == "Log ud"
            ).click().run()
            assert "Du er logget ud" in app.success[0].value
            assert not client.cookies
        finally:
            client.close()
