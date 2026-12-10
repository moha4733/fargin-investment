import httpx

# Adressen på vores lokale Flask-backend.
API_URL = "http://127.0.0.1:5001"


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
