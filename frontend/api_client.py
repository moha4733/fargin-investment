import os

import httpx

# Adressen på Flask-backenden. Docker Compose sætter API_URL til backend-servicen.
API_URL = os.environ.get("API_URL", "http://127.0.0.1:5001")


def get_health() -> dict[str, str]:
    # Send et GET-request med en timeout på 5 sekunder.
    response = httpx.get(f"{API_URL}/api/health", timeout=5.0)
    # Udløs en fejl, hvis serveren svarer med fx HTTP 404 eller 500.
    response.raise_for_status()
    # Omdan JSON-svaret til Python-data, her en dictionary.
    return response.json()


def get_projects(client: httpx.Client) -> list[dict]:
    response = client.get(f"{API_URL}/api/projects", timeout=5.0)
    response.raise_for_status()
    return response.json()


def get_project(client: httpx.Client, project_id: int) -> dict:
    response = client.get(f"{API_URL}/api/projects/{project_id}", timeout=5.0)
    response.raise_for_status()
    return response.json()


def login(client: httpx.Client, email: str, password: str) -> dict:
    # Brug samme klient, så Flask-sessionens cookie huskes efter login.
    response = client.post(
        f"{API_URL}/api/auth/login",
        json={"email": email, "password": password},
        timeout=5.0,
    )
    response.raise_for_status()
    return response.json()


def register(navn: str, email: str, password: str, telefon: str | None = None) -> dict:
    # Registrering kræver ingen session. Backend bestemmer rolle og id.
    response = httpx.post(
        f"{API_URL}/api/auth/register",
        json={"navn": navn, "email": email, "password": password, "telefon": telefon},
        timeout=5.0,
    )
    response.raise_for_status()
    return response.json()


def get_current_user(client: httpx.Client) -> dict:
    # Flask bruger klientens cookie til at finde den aktuelle bruger.
    response = client.get(f"{API_URL}/api/auth/me", timeout=5.0)
    response.raise_for_status()
    return response.json()


def logout(client: httpx.Client) -> None:
    # Bed Flask om at afslutte sessionen.
    response = client.post(f"{API_URL}/api/auth/logout", timeout=5.0)
    # 401 betyder, at sessionen allerede er ugyldig.
    if response.status_code != 401:
        response.raise_for_status()


def get_admin_overview(client: httpx.Client) -> dict:
    # Login-cookien følger med; Flask kontrollerer adminrollen.
    response = client.get(f"{API_URL}/api/admin/inquiries", timeout=5.0)
    response.raise_for_status()
    return response.json()


def update_inquiry_status(client: httpx.Client, inquiry_id: int, status: str) -> dict:
    response = client.patch(
        f"{API_URL}/api/admin/inquiries/{inquiry_id}",
        json={"status": status},
        timeout=5.0,
    )
    response.raise_for_status()
    return response.json()


def update_occupied_places(
    client: httpx.Client, project_id: int, occupied: int
) -> dict:
    response = client.patch(
        f"{API_URL}/api/admin/projects/{project_id}/places",
        json={"optagede_pladser": occupied},
        timeout=5.0,
    )
    response.raise_for_status()
    return response.json()


def send_inquiry(
    client: httpx.Client,
    projekt_id: int,
    navn: str,
    email: str,
    telefon: str | None = None,
) -> dict:
    # Samme klient sender login-cookien med henvendelsen.
    response = client.post(
        f"{API_URL}/api/inquiries",
        json={
            "projekt_id": projekt_id,
            "navn": navn,
            "email": email,
            "telefon": telefon,
        },
        timeout=30.0,
    )
    response.raise_for_status()
    return response.json()
