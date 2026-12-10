# Administration

Brugere med rollen `admin` starter i adminpanelet. **Investorpladser** og **Investorhenvendelser** vises i hver sin boks ved siden af hinanden på brede skærme og under hinanden på smalle skærme. Hver boks viser nøgletal og lader brugeren vælge ét projekt eller én henvendelse ad gangen. Flask kontrollerer rollen fra databasen ved hvert admin-request. Det er derfor ikke nok at ændre frontend eller sende `rolle: admin` i JSON.

## Endpoints

| Metode | URL | Indhold |
| --- | --- | --- |
| GET | `/api/admin/inquiries` | Returnerer `inquiries` med kontaktoplysninger, projekttitel, status og dato samt `projects` til pladsredigering. |
| PATCH | `/api/admin/inquiries/<inquiry_id>` | Modtager `{"status": "kontaktet"}`. Tilladte værdier: `ny`, `kontaktet`, `afsluttet`. |
| PATCH | `/api/admin/projects/<project_id>/places` | Modtager `{"optagede_pladser": 6}`. Kun heltal fra 0 til projektets samlede pladsantal. |

Alle tre kræver login og adminrolle. Manglende/ugyldigt login giver 401, investorrolle giver 403, ugyldigt input giver 400 og ukendt id giver 404. Vellykkede requests giver 200.

Projektlisten omfatter også kladder og lukkede projekter og vises, selv når ingen har sendt henvendelser. Statusændringer ændrer ikke pladser, og pladsændringer ændrer ikke henvendelser. JM opdaterer manuelt pladser efter godkendelse af en investor. Samtidige redigeringer bruger den senest gemte værdi; hent en frisk oversigt før redigering.

## Filer og flow

`frontend/views/admin.py` → `frontend/api_client.py` → `backend/controllers/admin_controller.py` → `backend/services/admin_service.py` → `backend/repositories/admin_repository.py` → SQLite.

- Controllerens `before_request` beskytter alle admin-routes samlet.
- Servicen validerer status og pladsantal.
- Repositoryet udfører parameteriseret SQL og gemmer opdateringer i transaktioner.
- Visningen henter friske data og viser en kvittering efter gemning.

Admin-repositoryet samler de få administrative opslag på tværs af bruger, projekt og henvendelse. Der er ikke en separat admintabel eller adminmodel.

## Klargør en lokal administrator

Der oprettes ingen virkelig adminkonto automatisk. Registrér først din egen konto i Streamlit. Åbn derefter Flask-shell fra projektmappen:

```bash
uv run flask --app backend shell
```

Kør følgende i shellen, og erstat e-mailen med din egen registrerede konto:

```python
from backend.db import get_db

db = get_db()
resultat = db.execute(
    "UPDATE bruger SET rolle = ? WHERE email = ?",
    ("admin", "din-registrerede-email@example.com"),
)
print(resultat.rowcount)  # 1 betyder, at kontoen blev fundet.
db.commit()
```

Afslut med `exit()`, og genindlæs Streamlit. Denne lokale handling er bevidst ikke et offentligt API-endpoint. Registrering via API'et opretter fortsat kun investorer.

## Afprøvning

Genstart Flask efter kodeændringer. Log ind som admin. Administrationen vises med det samme. Vælg **Projekter** for at se projektoversigten; interesseformularen vises kun for investorer. Hvis listen er tom, vises en besked; projekternes pladser kan stadig ændres. Henvendelser kan indsendes gennem interesseformularen, når PR #12 er merged. Denne branch kan testes uafhængigt af PR #12.

`tests/test_admin.py` bruger midlertidige konti, henvendelser og databaser. Testene dækker rollebeskyttelse, ændret/slettet adminrolle, status, pladsgrænser, ugyldige requests, tom oversigt og Streamlit-forløbet. Testkontoen findes ikke i jeres lokale database.

Loginstatus og logout vises kompakt øverst til højre på brede skærme. Fanen **Opret bruger** vises kun før login. Forbindelsestesten er fjernet fra brugergrænsefladen.
