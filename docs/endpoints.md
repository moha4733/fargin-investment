# API-endpoints

Flask-backenden kører på port 5001. Alle endpoints svarer med JSON. Fejl har formen `{"error": "..."}` med en kort dansk besked.

Login bruger en signeret session-cookie, som Flask sætter ved `POST /api/auth/login`. Klienten skal genbruge den samme cookie i de efterfølgende kald. Streamlit gør det med én `httpx.Client` pr. bruger. Admin-endpoints kontrollerer brugerens aktuelle rolle i databasen ved hvert request. Skjulte knapper i frontend er ikke adgangskontrol.

## Oversigt

| Metode | URL | Formål | Adgang |
| --- | --- | --- | --- |
| GET | `/api/health` | Kontrollér, at Flask svarer | Alle |
| POST | `/api/auth/register` | Opret en investorbruger | Alle |
| POST | `/api/auth/login` | Log ind med e-mail og password | Alle |
| POST | `/api/auth/logout` | Afslut session | Logget ind |
| GET | `/api/auth/me` | Hent aktuel bruger | Logget ind |
| GET | `/api/projects` | Projektoversigt | Logget ind |
| GET | `/api/projects/<project_id>` | Detaljer inklusive billeder | Logget ind |
| POST | `/api/inquiries` | Indsend interesse og kontaktdata | Logget ind |
| GET | `/api/admin/inquiries` | Se alle henvendelser og projekter | Admin |
| PATCH | `/api/admin/inquiries/<inquiry_id>` | Opdatér status for opfølgning | Admin |
| PATCH | `/api/admin/projects/<project_id>/places` | Opdatér optagede pladser | Admin |

Se de registrerede routes med:

```bash
uv run flask --app backend routes
```

Med Docker: `docker compose exec backend flask --app backend routes`.

## Ansvar og flow

Streamlit viser formularer. `frontend/api_client.py` sender HTTP-requests til den adresse, der står i `API_URL` (standard `http://127.0.0.1:5001`, i Docker `http://backend:5001`). Controllers i `backend/controllers/` læser JSON, kontrollerer adgang og returnerer JSON med en passende HTTP-status. Services samler forretningslogik. Repositories kører parameteriseret SQL gennem `get_db()`. Models beskriver dataobjekterne.

| Fil i `backend/controllers/` | Endpoints |
| --- | --- |
| `auth_controller.py` | Registrering, login, logout og aktuel bruger |
| `project_controller.py` | Projektoversigt og projektdetaljer |
| `inquiry_controller.py` | Interesseformular |
| `admin_controller.py` | Henvendelser, opfølgning og pladser |

Controllerne er Flask-Blueprints og registreres i `backend/__init__.py`.

## Health: GET /api/health

Svarer `200` med `{"status": "ok"}`. Endpointet viser kun, at Flask svarer. Docker Compose bruger det til at vente på backenden, før frontenden startes.

## Auth

### POST /api/auth/register

Kan kaldes uden login. Input er `navn`, `email`, `password` og valgfri `telefon`.

- E-mailen gemmes med små bogstaver og skal indeholde præcis ét `@`.
- Passwordet skal være mindst 8 tegn og gemmes kun som hash.
- Backend sætter altid rollen til `investor`. Et `rolle`-felt i JSON ignoreres.
- `201`: `{"message": ..., "user": {"navn", "email", "rolle"}}`.
- `400`: ugyldigt input eller JSON. `409`: e-mailen er allerede registreret.

Password og password-hash returneres aldrig.

### POST /api/auth/login

Input er `email` og `password`. En eventuel gammel session ryddes først.

- `200`: `{"message": ..., "user": {"navn", "email", "rolle"}}` og en session-cookie.
- `400`: manglende felter eller JSON. `401`: forkert e-mail eller password.

### GET /api/auth/me

- `200`: `{"user": {"navn", "email", "telefon", "rolle"}}`.
- `401`: manglende eller ugyldig session. Sessionen ryddes.

### POST /api/auth/logout

- `200`: `{"message": "Du er logget ud."}`. Sessionen ryddes.
- `401`: der var ingen gyldig session.

## Projekter

Begge endpoints kræver login (`401` uden) og viser kun projekter med status `aabent`.

### GET /api/projects

Returnerer en liste. Hvert projekt har:

| Felt | Indhold |
| --- | --- |
| `project_id` | Projektets id |
| `title`, `beliggenhed`, `beskrivelse` | Tekst til kortet |
| `minimum_ore` | Minimumsinvestering i øre, fx `75000000` = 750.000 kr. |
| `forventet_afkast_promille` | Forventet årligt afkast i promille, fx `42` = 4,2 % |
| `pladser_i_alt`, `ledige_pladser` | Pladser i alt og ledige (`pladser_i_alt - optagede_pladser`) |
| `forsidebillede` | Sti relativ til `frontend/assets/` eller `null` |

### GET /api/projects/\<project_id\>

Returnerer de samme tal som oversigten samt `afkastscenarie`, `risici`, `salgsvilkaar` og `billeder`. `billeder` er en liste, hvor hvert element har `filsti` (relativ til `frontend/assets/`), `billedtype` (`grund` eller `planlagt_byggeri`) og `alt_tekst`. Projekter uden billeder får en tom liste.

- `404`: projektet findes ikke eller er ikke åbent.

Den forventede udbetaling om året, som vises i Streamlit, beregnes i frontend som `minimum_ore × forventet_afkast_promille / 1000`. Tallene er fiktive.

## Interessehenvendelse: POST /api/inquiries

Kræver login. Input er `projekt_id` (heltal), `navn`, `email` og valgfri `telefon`. Bruger-id hentes fra sessionen; et bruger-id i JSON ignoreres. Projektet skal være åbent.

- `201`: `{"henvendelse_id", "email_status", "message"}`.
- `400`: ugyldigt input eller JSON.
- `401`: manglende eller ugyldig session.
- `404`: projektet findes ikke eller er ikke åbent.
- `409`: brugeren har allerede henvendt sig om projektet, eller e-mailen tilhører en anden bruger.

Flow: Streamlit-formular → `api_client.send_inquiry` → inquiry-controller → inquiry-service → inquiry-repository → SQLite.

Kontaktoplysninger og henvendelse gemmes i samme transaktion. Kontaktoplysningerne opdaterer brugerprofilen, inklusive login-e-mailen. Ved en fejl gemmes ingen af ændringerne. Henvendelsen får status `ny` og oprettelsestidspunkt fra databasen. Pladsantallet ændres aldrig.

Efter gemningen forsøges separate e-mails til investoren og Fargin Investment. En mailfejl ændrer ikke gemningen. `email_status` oplyser status for begge modtagere; se [mailvejledningen](email.md).

## Administration

Alle tre kræver login og adminrolle: `401` uden gyldig session, `403` for investorer, `400` ved ugyldigt input og `404` ved ukendt id.

| Metode | URL | Input | Svar |
| --- | --- | --- | --- |
| GET | `/api/admin/inquiries` | – | `inquiries` med kontaktoplysninger, projekttitel, status og dato samt `projects` til pladsredigering |
| PATCH | `/api/admin/inquiries/<inquiry_id>` | `{"status": "kontaktet"}` (`ny`, `kontaktet` eller `afsluttet`) | `{"message": "Opfølgningsstatus er gemt."}` |
| PATCH | `/api/admin/projects/<project_id>/places` | `{"optagede_pladser": 6}` (0 til pladser i alt) | `{"message": "Antal optagede pladser er gemt."}` |

Se [adminvejledningen](admin.md) for flow og afprøvning.

## Uden for scope

Platformen gennemfører ingen betalinger, og projekter oprettes og slettes ikke via API'et. Eksempelprojekterne indlæses fra `backend/seed.sql` af `init-db`.
