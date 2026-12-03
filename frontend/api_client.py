import httpx

API_URL = "http://127.0.0.1:5001"


def get_health() -> dict[str, str]:
    response = httpx.get(f"{API_URL}/api/health", timeout=5.0)
    response.raise_for_status()
    return response.json()
