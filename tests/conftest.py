import pytest


@pytest.fixture(autouse=True)
def isolate_email_settings(monkeypatch):
    # Tests må aldrig sende mails med udviklerens rigtige Resend-nøgle.
    for key in ("RESEND_API_KEY", "RESEND_FROM_EMAIL", "FARGIN_EMAIL"):
        monkeypatch.delenv(key, raising=False)
