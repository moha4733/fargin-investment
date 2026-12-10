# API-endpoints til fælles livekodning

`GET /api/health`, auth, projektoversigt, projektdetaljer, `POST /api/inquiries` og de tre admin-endpoints er implementeret. Auth bruger en signeret session-cookie. Admin-endpoints kontrollerer brugerens aktuelle adminrolle i databasen. Se [adminvejledningen](admin.md).

| Metode | URL | Formål | Planlagt adgang |
| --- | --- | --- | --- |
| GET | `/api/health` | Kontrollér, at Flask svarer | Alle |
| POST | `/api/auth/register` | Opret en investorbruger | Alle |
| POST | `/api/auth/login` | Log ind med e-mail og password | Alle |
| POST | `/api/auth/logout` | Afslut session | Logget ind |
| GET | `/api/auth/me` | Hent aktuel bruger | Logget ind |
| GET | `/api/projects` | Projektoversigt | Logget ind |
| GET | `/api/projects/<project_id>` | Detaljer inklusive billeder | Logget ind |
| POST | `/api/inquiries` | Indsend interesse og kontaktdata | Logget ind |
| GET | `/api/admin/inquiries` | Se alle henvendelser | Admin |
| PATCH | `/api/admin/inquiries/<inquiry_id>` | Opdatér status for opfølgning | Admin |
| PATCH | `/api/admin/projects/<project_id>/places` | Opdatér optagede pladser | Admin |

## Filer, vi selv skal udfylde

| Fil i `backend/controllers/` | Planlagte funktioner |
| --- | --- |
| `auth_controller.py` | Brugeroprettelse, login, logout og aktuel bruger |
| `project_controller.py` | Projektoversigt og projektdetaljer |
| `inquiry_controller.py` | Indsend interesseformular |
| `admin_controller.py` | Hent henvendelser, opdatér opfølgning og pladser |

Filerne er Python-moduler. Flask kræver ikke en controllerklasse som i Java. `Blueprint` er den Flask-klasse, vi senere bruger til at samle endpoints. `noqa: F401` ved importen fortæller Ruff, at den bevidst ikke bruges endnu; markeringen kan fjernes, når vi bruger importen.

## Ansvar og rækkefølge

Streamlit viser formularer. `frontend/api_client.py` sender HTTP-requests. Controllers læser JSON, kontrollerer adgang og returnerer JSON med en passende HTTP-status. Services samler forretningslogik ved behov. Repositories kører parameteriseret SQL gennem `get_db()`. Models beskriver de dataobjekter, I vælger at bruge.

Vi vil bruge Blueprints til at samle routes i fire controllerfiler. Når vi skriver dem, skal vi også registrere dem i `backend/__init__.py`. Et Blueprint er en del af Flask og kræver ingen ny dependency.

Start med brugermodel og bruger-repository, derefter brugeroprettelse, login, logout og aktuel bruger. Fortsæt med projektvisning, interesseformular og administration. Implementér og test ét endpoint ad gangen. Opret først de konkrete service- og repositoryfunktioner, når I når til dem.

Ved login skal passwords kontrolleres mod hashes. Streamlit-klienten skal senere bevare sessionen mellem requests for den enkelte bruger. Backend skal selv kontrollere login og adminrolle; skjulte knapper er ikke adgangskontrol.

Interesseformularen sender `projekt_id`, `navn`, `email` og valgfri `telefon`. Ifølge ER-diagrammet gemmes kontaktdata på brugeren, så gemning af kontaktdata og henvendelse skal ske i samme transaktion. Bruger-id hentes fra sessionen. En henvendelse ændrer aldrig pladsantallet.

Admin sender `status` ved opfølgning og `optagede_pladser` ved ændring af pladser. Projektbilleder følger med projektdetaljerne; der er ikke behov for et separat billed-API nu. E-mailafsendelse sker efter gemning som del af behandling af en henvendelse, ikke gennem et selvstændigt offentligt endpoint.

`GET /api/projects` returnerer `forsidebillede` som en sti relativ til `frontend/assets/` eller `null`. `GET /api/projects/<project_id>` returnerer `billeder` som en liste. Hvert element har `filsti` (relativ til samme mappe), `billedtype` og `alt_tekst`. Projekter uden billeder får en tom liste.

Betalinger og oprettelse/sletning af projekter er ikke en del af dette endpoint-skelet.

## Brugeroprettelse: POST /api/auth/register

Endpointet planlægges i `auth_controller.py` og kan kaldes uden login.

- Input: `navn`, `email`, `password` og valgfri `telefon` i JSON.
- Validér obligatoriske felter og e-mail, og fastlæg en passwordregel.
- Hash passwordet inden lagring; gem aldrig passwordet i klartekst.
- Backend fastsætter rollen til `investor`. Klienten må ikke kunne oprette en administrator ved at sende `rolle`.
- Gem brugeren gennem bruger-repositoryet med parameteriseret SQL.
- Svar med `201 Created` og brugerens id, navn, e-mail og rolle. Returnér aldrig password eller password-hash.
- Svar med `400 Bad Request` ved ugyldigt input og `409 Conflict`, hvis e-mailen allerede er registreret.
- Efter oprettelse logger brugeren ind gennem `/api/auth/login`.

Registrerings-endpointet er implementeret med svarene beskrevet ovenfor.

## Se registrerede routes

Kommandoen viser kun eksisterende routes, ikke de planlagte endpoints ovenfor.

```bash
uv run flask --app backend routes
```


## Interessehenvendelse: POST /api/inquiries

Kræver en gyldig login-session. Input er `projekt_id` (heltal), `navn`, `email` og valgfri `telefon`. Backend henter bruger-id fra sessionen; et bruger-id i JSON ignoreres. Projektet skal være åbent.

- `201`: henvendelsen er gemt; svaret indeholder `henvendelse_id` og en kvittering.
- `400`: ugyldigt input eller JSON.
- `401`: manglende eller ugyldig login-session.
- `404`: projektet findes ikke eller er ikke åbent.
- `409`: brugeren har allerede henvendt sig om projektet, eller e-mailen tilhører en anden bruger.

Flow: Streamlit-formular → `api_client.send_inquiry` → inquiry-controller → inquiry-service → inquiry-repository → SQLite.

Kontaktoplysninger og henvendelse gemmes i samme transaktion. Kontaktoplysningerne opdaterer brugerprofilen, inklusive login-e-mailen. Ved en fejl gemmes ingen af ændringerne. Henvendelsen får status `ny` og oprettelsestidspunkt fra databasen. Pladsantallet ændres aldrig. Efter commit forsøges separate e-mails til investoren og Fargin Investment. Mailfejl ændrer ikke gemningen. Svaret indeholder også `email_status` for begge modtagere; se [mailvejledningen](email.md).

I Streamlit vælger brugeren **Se projekt** og udfylder **Bed om at blive kontaktet**. Navn og e-mail er udfyldt fra profilen, og telefonnummer er valgfrit. Kvitteringen vises på skærmen efter en vellykket indsendelse.
