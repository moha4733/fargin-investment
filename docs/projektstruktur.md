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
│   │   ├── __init__.py
│   │   ├── auth_controller.py
│   │   ├── project_controller.py
│   │   ├── inquiry_controller.py
│   │   └── admin_controller.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── project_service.py
│   │   ├── inquiry_service.py
│   │   └── email_service.py
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── user_repository.py
│   │   ├── project_repository.py
│   │   ├── inquiry_repository.py
│   │   └── project_image_repository.py
│   └── models/
│       ├── __init__.py
│       ├── user.py
│       ├── project.py
│       ├── inquiry.py
│       └── project_image.py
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
| `backend/models/` | Beskriver dataobjekter for brugere, projekter, henvendelser og projektbilleder. |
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

## Tomme filer til fælles kodning

De nye model-, repository- og servicefiler er helt tomme. Klasser, funktioner og imports skriver vi selv. Controllerfilerne har foreløbig kun en import af `Blueprint`. Ingen af de planlagte endpoints er implementeret endnu.

| Filer | Planlagt ansvar |
| --- | --- |
| `models/user.py`, `project.py`, `inquiry.py`, `project_image.py` | Dataobjekter svarende til tabellerne bruger, projekt, henvendelse og projektbillede. |
| `repositories/user_repository.py` | SQL til oprettelse og opslag af brugere. |
| `repositories/project_repository.py` | SQL til projekter og opdatering af optagede pladser. |
| `repositories/inquiry_repository.py` | SQL til henvendelser og opfølgningsstatus. |
| `repositories/project_image_repository.py` | SQL til projektets billeder. |
| `services/auth_service.py` | Brugeroprettelse, validering og kontrol af password-hash. |
| `services/project_service.py` | Regler for investorpladser og beregning af ledige pladser. |
| `services/inquiry_service.py` | Samlet behandling af kontaktdata og interessehenvendelser. |
| `services/email_service.py` | Senere integration med Resend. |

Der er ikke behov for en separat adminmodel eller et admin-repository: en administrator er en bruger med rollen `admin`. Servicefilerne er fordelt efter ansvar og behøver ikke én fil pr. tabel.

## Filer, der oprettes senere

- Visninger i `frontend/views/` og billeder i `frontend/assets/images/`.
- Flere tests i `tests/`, efterhånden som funktionerne implementeres.
- `.env.example`: eksempel på nødvendige miljøvariabler uden hemmeligheder.
- Dockerfiles og `compose.yaml`: samlet opstart, når frontend og backend fungerer.

SQLite-databasen ligger efter initialisering i `instance/fargin.sqlite`, som allerede er udelukket fra Git gennem `.gitignore`.

Vi opretter ikke alle planlagte filer på forhånd. Strukturen udvides ét trin ad gangen, så hver fil har et tydeligt formål.
