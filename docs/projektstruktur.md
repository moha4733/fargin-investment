# Projektstruktur

Vi bruger en simpel MVC-inspireret, lagdelt arkitektur med Flask som backend og Streamlit som View. Vi bruger ikke HTML-templates, CSS eller Jinja til frontend.

## Oprettet struktur

```text
fargin-investment/
├── backend/
│   ├── __init__.py
│   ├── db.py
│   ├── schema.sql
│   ├── seed.sql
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
│   ├── main.py
│   ├── api_client.py
│   └── views/
│       └── __init__.py
├── tests/
│   └── test_db.py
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

`backend/__init__.py` opretter Flask-appen og registrerer databaseoprydning og CLI-kommandoen `init-db`. De øvrige `__init__.py`-filer er foreløbig tomme. De markerer mapperne som Python-pakker og gør det muligt senere at importere kode fra dem.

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

## Database og tests

- `backend/db.py` åbner en SQLite-forbindelse ved behov, genbruger den i samme app-kontekst og lukker den bagefter. Fremmednøgler aktiveres på hver forbindelse.
- `backend/schema.sql` definerer de fire tabeller og deres begrænsninger.
- `backend/seed.sql` indsætter det fiktive Hvidovre-projekt, hvis projekt-id 1 ikke allerede findes.
- `tests/test_db.py` kontrollerer initialisering, bevarelse af data, forbindelsens levetid og databasebegrænsninger i midlertidige databaser.
- `frontend/main.py` viser forbindelsestesten, og `frontend/api_client.py` kalder Flask med httpx.

## Filer, der oprettes senere

- Konkrete filer i `models/`, `controllers/`, `repositories/` og `services/`: oprettes sammen med de funktioner, der har brug for dem.
- Visninger i `frontend/views/` og billeder i `frontend/assets/images/`.
- Flere tests i `tests/`, efterhånden som funktionerne implementeres.
- `.env.example`: eksempel på nødvendige miljøvariabler uden hemmeligheder.
- Dockerfiles og `compose.yaml`: samlet opstart, når frontend og backend fungerer.

SQLite-databasen ligger efter initialisering i `instance/fargin.sqlite`, som allerede er udelukket fra Git gennem `.gitignore`.

Vi opretter ikke alle planlagte filer på forhånd. Strukturen udvides ét trin ad gangen, så hver fil har et tydeligt formål.
