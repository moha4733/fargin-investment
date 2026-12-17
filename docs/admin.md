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

## Opret en administrator

Der oprettes ingen adminkonto automatisk, og registrering via API'et opretter kun investorer. Registrér først kontoen i Streamlit under **Opret bruger**, og giv den derefter adminrollen fra terminalen i projektmappen.

Med Docker Compose:

```bash
docker compose exec backend flask --app backend make-admin din@email.dk
```

Uden Docker:

```bash
uv run flask --app backend make-admin din@email.dk
```

Kommandoen skriver en fejl, hvis ingen bruger har den e-mail. Log ud og ind igen i Streamlit bagefter. Kommandoen er bevidst ikke et offentligt API-endpoint.

## Afprøvning

Log ind som admin. Administrationen vises med det samme. Vælg **Projekter** for at se projektoversigten; interesseformularen vises kun for investorer. Hvis der ingen henvendelser er, vises en besked; projekternes pladser kan stadig ændres. Send en henvendelse som investor for at se den i adminpanelet.

`tests/test_admin.py` bruger midlertidige konti, henvendelser og databaser. Testene dækker rollebeskyttelse, ændret/slettet adminrolle, status, pladsgrænser, ugyldige requests, tom oversigt og Streamlit-forløbet. Testkontoen findes ikke i jeres lokale database.

Loginstatus og logout vises kompakt øverst til højre på brede skærme. Fanen **Opret bruger** vises kun før login. Forbindelsestesten er fjernet fra brugergrænsefladen.
