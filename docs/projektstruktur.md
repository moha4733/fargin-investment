# Projektstruktur

Vi bruger en simpel MVC-inspireret, lagdelt arkitektur med Flask som backend og Streamlit som View. Vi bruger ikke HTML-templates, CSS eller Jinja til frontend.

## Oprettet struktur

```text
fargin-investment/
├── backend/
│   ├── __init__.py
│   ├── controllers/
│   │   └── __init__.py
│   ├── services/
│   │   └── __init__.py
│   ├── repositories/
│   │   └── __init__.py
│   └── models/
│       └── __init__.py
├── frontend/
│   ├── __init__.py
│   └── views/
│       └── __init__.py
├── docs/
│   ├── er-diagram.md
│   ├── projektstruktur.md
│   └── skitser.md
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
└── README.md
```

Alle `__init__.py`-filer er foreløbig tomme. De markerer mapperne som Python-pakker og gør det muligt senere at importere kode fra dem.

## Ansvar

| Pakke eller fil | Ansvar |
| --- | --- |
| `backend/` | Samler Flask-backenden. |
| `backend/controllers/` | Håndterer HTTP-requests og responses gennem Flasks routes. |
| `backend/services/` | Samler forretningslogik, når der er et reelt behov. Simple funktioner er tilstrækkelige. |
| `backend/repositories/` | Læser og skriver data i SQLite med parameteriseret SQL. |
| `backend/models/` | Beskriver dataobjekter for brugere, projekter og henvendelser. |
| `frontend/` | Samler Streamlit-appen og senere klienten til backendens API. |
| `frontend/views/` | Indeholder senere visninger til login, projekt, interesseformular og administration. |
| `docs/` | Indeholder projektbeskrivelse, ER-diagram og sideskitser. |
| `pyproject.toml` | Beskriver projektet og dets dependencies. |
| `uv.lock` | Låser dependency-versioner. |

## Planlagt kommunikation

```text
Streamlit → httpx → Flask-controller → service ved behov → repository → SQLite
```

Flasks routes er vores controllers; der er ikke et særskilt lag mellem Flask og controllerne. En controller kan kalde et repository direkte, hvis der ikke er forretningslogik, som kræver en service. Frontend kommunikerer med backend gennem API'et og tilgår ikke databasen direkte.

## Filer, der oprettes senere

- `backend/db.py` og `backend/schema.sql`: databaseforbindelse og tabeldefinitioner.
- Konkrete filer i `models/`, `controllers/`, `repositories/` og `services/`: oprettes sammen med de funktioner, der har brug for dem.
- `frontend/main.py` og `frontend/api_client.py`: Streamlit-startfil og HTTP-kald til backend.
- Visninger i `frontend/views/` og billeder i `frontend/assets/images/`.
- `tests/`: relevante tests, efterhånden som funktionerne implementeres.
- `.env.example`: eksempel på nødvendige miljøvariabler uden hemmeligheder.
- Dockerfiles og `compose.yaml`: samlet opstart, når frontend og backend fungerer.

SQLite-databasen skal senere ligge i `instance/`, som allerede er udelukket fra Git gennem `.gitignore`.

Vi opretter ikke alle planlagte filer på forhånd. Strukturen udvides ét trin ad gangen, så hver fil har et tydeligt formål.
