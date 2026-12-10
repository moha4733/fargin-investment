import json
import sqlite3
from unittest.mock import patch

import httpx
import pytest

from backend import create_app
from backend.db import get_db
from backend.services.auth_service import register_user
from backend.services.email_service import send_inquiry_emails


@pytest.fixture
def app(tmp_path):
    app = create_app()
    app.config.update(
        TESTING=True,
        DATABASE=str(tmp_path / "mail.sqlite"),
        RESEND_API_KEY="test-key-not-real",
        RESEND_FROM_EMAIL="Fargin <sender@example.com>",
        FARGIN_EMAIL="office@example.com",
    )
    assert app.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    with app.app_context():
        register_user("Investor", "investor@example.com", "TestPassword123!")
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


def inquiry(client, **changes):
    data = {"projekt_id": 1, "navn": "Investor", "email": "investor@example.com"}
    data.update(changes)
    return client.post("/api/inquiries", json=data)


def response(status=200, data=None):
    return httpx.Response(
        status,
        json=data if data is not None else {"id": "test-mail-id"},
        request=httpx.Request("POST", "https://api.resend.com/emails"),
    )


def test_two_separate_emails_after_commit(app, client):
    payloads = []

    def fake_send(url, **kwargs):
        assert url == "https://api.resend.com/emails"
        assert kwargs["headers"]["Authorization"] == "Bearer test-key-not-real"
        # En separat forbindelse kan kun se data, som allerede er committed.
        with sqlite3.connect(app.config["DATABASE"]) as db:
            assert db.execute("SELECT COUNT(*) FROM henvendelse").fetchone()[0] == 1
        payloads.append(kwargs["json"])
        return response()

    with patch("backend.services.email_service.httpx.post", side_effect=fake_send):
        result = inquiry(client)
    assert result.status_code == 201
    assert result.json["email_status"] == {"investor": "accepted", "fargin": "accepted"}
    assert [p["to"] for p in payloads] == [
        ["investor@example.com"],
        ["office@example.com"],
    ]
    assert "uforpligtende" in payloads[0]["text"]
    assert "reserverer ikke" in payloads[0]["text"]
    assert "Telefon: Ikke oplyst" in payloads[1]["text"]
    assert "password" not in json.dumps(payloads)


@pytest.mark.parametrize(
    "outcomes,expected",
    [
        ([500, 200], {"investor": "failed", "fargin": "accepted"}),
        ([200, 429], {"investor": "accepted", "fargin": "failed"}),
        ([500, 500], {"investor": "failed", "fargin": "failed"}),
    ],
)
def test_mail_failure_preserves_inquiry(app, client, outcomes, expected, caplog):
    with app.app_context():
        before = (
            get_db()
            .execute("SELECT optagede_pladser FROM projekt WHERE projekt_id = 1")
            .fetchone()[0]
        )
    with patch(
        "backend.services.email_service.httpx.post",
        side_effect=[response(s) for s in outcomes],
    ) as send:
        result = inquiry(client)
    assert result.status_code == 201
    assert result.json["email_status"] == expected
    assert send.call_count == 2
    with app.app_context():
        db = get_db()
        row = db.execute("SELECT * FROM henvendelse").fetchone()
        assert row["status"] == "ny"
        assert row["henvendelse_id"] == result.json["henvendelse_id"]
        assert (
            db.execute(
                "SELECT optagede_pladser FROM projekt WHERE projekt_id = 1"
            ).fetchone()[0]
            == before
        )
    assert "test-key-not-real" not in caplog.text
    assert "investor@example.com" not in caplog.text


@pytest.mark.parametrize(
    "failure",
    [
        httpx.ReadTimeout("timeout"),
        httpx.ConnectError("offline"),
        response(200, {}),
        response(200, []),
        httpx.Response(
            200,
            text="not json",
            request=httpx.Request("POST", "https://api.resend.com/emails"),
        ),
    ],
)
def test_timeout_or_invalid_reply_still_attempts_company(app, client, failure):
    with patch(
        "backend.services.email_service.httpx.post", side_effect=[failure, response()]
    ) as send:
        result = inquiry(client)
    assert result.status_code == 201
    assert result.json["email_status"] == {"investor": "failed", "fargin": "accepted"}
    assert send.call_count == 2


def test_missing_settings(app, client):
    app.config["RESEND_API_KEY"] = ""
    with patch("backend.services.email_service.httpx.post") as send:
        result = inquiry(client)
        send.assert_not_called()
    assert result.status_code == 201
    assert result.json["email_status"] == {
        "investor": "not_configured",
        "fargin": "not_configured",
    }


def test_missing_company_address_only_skips_company(app):
    app.config["FARGIN_EMAIL"] = ""
    with (
        app.app_context(),
        patch(
            "backend.services.email_service.httpx.post", return_value=response()
        ) as send,
    ):
        statuses = send_inquiry_emails(
            1, "Projekt", "Test", "investor@example.com", None
        )
    assert statuses == {"investor": "accepted", "fargin": "not_configured"}
    assert send.call_count == 1


def test_invalid_or_duplicate_inquiry_does_not_send(client):
    with patch(
        "backend.services.email_service.httpx.post", return_value=response()
    ) as send:
        assert inquiry(client, navn="").status_code == 400
        send.assert_not_called()
        assert inquiry(client).status_code == 201
        assert send.call_count == 2
        assert inquiry(client).status_code == 409
        assert send.call_count == 2


def test_database_failure_does_not_send(app, client):
    with (
        patch(
            "backend.services.inquiry_service.create_inquiry",
            side_effect=sqlite3.OperationalError("test failure"),
        ),
        patch("backend.services.email_service.httpx.post") as send,
    ):
        with pytest.raises(sqlite3.OperationalError):
            inquiry(client)
        send.assert_not_called()
