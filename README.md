# Fargin Investment

Python-eksamensprojekt på datamatikeruddannelsen, udviklet af to studerende.

Fargin Investment er en fiktiv ejendomsinvesteringsplatform. Investorer kan oprette en konto, logge ind, se seks fiktive ejendomsprojekter med billeder og forventet afkast og sende en uforpligtende henvendelse om et projekt. Administratoren (JM) kan følge op på henvendelser og manuelt opdatere antallet af ledige investorpladser.

## Kom hurtigt i gang med Docker

Det kræver kun [Docker Desktop](https://www.docker.com/products/docker-desktop/) (eller Docker Engine med Compose). Python og uv skal ikke installeres.

```bash
git clone https://github.com/moha4733/fargin-investment.git
cd fargin-investment
docker compose up --build
```

Åbn http://localhost:8501, når terminalen viser, at Streamlit kører. Første opstart tager et par minutter, fordi imaget bygges.

1. Vælg fanen **Opret bruger**, og opret en konto.
2. Log ind. Du ser projektoversigten og kan åbne et projekt og sende en henvendelse.
3. Gør kontoen til administrator for at se adminpanelet. Kør i en ny terminal i samme mappe:

   ```bash
   docker compose exec backend flask --app backend make-admin din@email.dk
   ```

   Log ud og ind igen. Administratoren starter i **Administration** og kan skifte til **Projekter**.

Backendens API svarer på http://localhost:5001/api/health.

| Handling | Kommando |
| --- | --- |
| Start i baggrunden | `docker compose up --build -d` |
| Se log | `docker compose logs -f` |
| Stop (data bevares) | `docker compose down` |
| Stop og slet databasen | `docker compose down -v` |

Compose starter to containere fra samme image: `backend` (Flask på port 5001) og `frontend` (Streamlit på port 8501). Backenden kører `init-db` ved hver start, så databasen oprettes eller migreres automatisk med eksempelprojekterne. SQLite-filen ligger i volumet `fargin-data` og overlever genstart. Frontend kalder backenden via `API_URL=http://backend:5001`.

Er port 8501 eller 5001 optaget, kan andre porte vælges: `FRONTEND_PORT=8601 BACKEND_PORT=5101 docker compose up --build`.

En `.env` er valgfri. Uden den virker alt undtagen afsendelse af e-mails, og logins nulstilles ved genstart af backenden. Se [Login og session](#login-og-session) og [E-mail med Resend](#e-mail-med-resend).

## Status

Alle planlagte funktioner er implementeret: registrering, login og logout med session-cookie, projektoversigt og projektdetaljer med billeder, interesseformular med e-mailkvittering via Resend og adminpanel med opfølgning på henvendelser og pladser. Hele platformen kan startes med Docker Compose. Projekterne og deres tal er fiktive.

## Valgte teknologier

- Python 3.12+ som programmeringssprog.
- Flask til backend og REST API.
- Streamlit til frontend.
- httpx til HTTP-kommunikation mellem frontend og backend samt med Resend.
- SQLite med almindelig, parameteriseret SQL til datalagring.
- Resend til e-mailkvitteringer og beskeder til JM.
- uv til dependencies og Ruff til linting og formatering.
- pytest til automatiserede tests.
- Docker Compose til samlet opstart af frontend og backend.

Flask, Streamlit og httpx er deklareret i `pyproject.toml`, og pytest og Ruff er deklareret som udviklingsdependencies. SQLite understøttes af Pythons standardbibliotek.

## Lokal udvikling uden Docker

Installer projektets dependencies med `uv sync`. Det opretter et lokalt virtuelt miljø i `.venv/` og bruger versionerne fra `uv.lock`.

### Opret den lokale database

Kør fra projektets rodmappe efter `uv sync`:

```bash
uv run flask --app backend init-db
```

Kommandoen opretter `instance/fargin.sqlite`, kører `backend/schema.sql` og indlæser `backend/seed.sql`. Hver udvikler har sin egen lokale database; databasefilen er udelukket fra Git.

Kommandoen kan køres igen uden at slette brugere, henvendelser eller pladsændringer. Den migrerer også ældre databaser, hvor projekttabellen havde `loebetid_maaneder` i stedet for `forventet_afkast_promille`, og opdaterer beløb og afkast på eksempelprojekterne.

### Start backenden

```bash
uv run flask --app backend run --port 5001
```

Åbn http://127.0.0.1:5001/api/health i browseren. Svaret skal være `{"status":"ok"}`. Endpointet viser, at Flask-appen svarer; det kontrollerer ikke database eller eksterne tjenester.

Stop serveren med `Ctrl+C` i terminalen.

### Start frontenden

Lad Flask køre, og åbn en anden terminal i projektets rodmappe:

```bash
uv run python -m streamlit run frontend/main.py
```

Åbn http://localhost:8501 og log ind eller opret en bruger. Frontend bruger `http://127.0.0.1:5001` som backend, medmindre miljøvariablen `API_URL` siger andet. Loginstatus og logout vises øverst til højre. Administratorer starter i et overblik med separate bokse til investorpladser og henvendelser; investorer ser projektoversigten.

### Opret en administrator

Registrér først kontoen i Streamlit, og kør derefter:

```bash
uv run flask --app backend make-admin din@email.dk
```

## Test

```bash
uv run python -m pytest
uv run ruff check backend frontend tests
uv run ruff format --check backend frontend tests
```

Testene bruger midlertidige databaser og ændrer ikke din lokale database.

## Endpoints

Se [API-endpoints](docs/endpoints.md) for alle routes, adgangskrav, input og svar.

[Se alle 11 endpoints i Swagger](docs/swagger-endpoints.png). OpenAPI-filen kan importeres i Swagger Editor. [Hent OpenAPI-filen](docs/openapi.json)

## Arkitektur

Streamlit er vores View og kalder Flask REST API gennem httpx. Flasks routes fungerer som controllers. Controllers bruger services, når der er forretningslogik at samle, og repositories håndterer kommunikationen med SQLite. Models beskriver dataobjekterne.

Se [projektstrukturen](docs/projektstruktur.md), [ER-diagrammet](docs/er-diagram.md) og [sideskitserne](docs/skitser.md).

## Centrale forretningsregler

- Alle projektdata er fiktive.
- JM fastsætter minimumsinvesteringen; investoren indtaster ikke et beløb.
- En henvendelse er uforpligtende og reserverer ikke en investorplads.
- Kun administratoren kan ændre antallet af ledige pladser.
- Platformen gennemfører ingen betalinger.
- Afkastscenarier er illustrative og ikke garanterede.
- En henvendelse skal være gemt og synlig for JM, selv hvis e-mailafsendelsen fejler.

API-nøgler skal opbevares i miljøvariabler og må ikke lægges i Git.


## Login og session

Auth-API'et har registrering, login, logout og aktuel bruger. Login kræver JSON med `email` og `password`. Brug samme HTTP-klient og dens cookies til efterfølgende kald til `/api/auth/me` og `/api/auth/logout`. Streamlit har en loginformular i `frontend/views/login.py`. Hver bruger har sin egen `httpx.Client` i `st.session_state`, så cookies ikke deles mellem brugere. Formularen kræver en bruger oprettet via registrerings-API’et. Fanen **Opret bruger** viser registreringsformularen fra `frontend/views/register.py`. Efter oprettelse kan brugeren logge ind under **Log ind**. Når klienten har en sessionscookie, kontrolleres login via `/api/auth/me` ved hver Streamlit-kørsel. En ugyldig session viser loginformularen igen. **Log ud** kalder `/api/auth/logout` og rydder cookies og profiloplysninger.

Flask bruger `SECRET_KEY` fra miljøet til at underskrive session-cookies. Uden variablen genereres en tilfældig nøgle ved opstart, så lokale logins bortfalder ved genstart. Ved flere serverprocesser skal de dele samme nøgle. Sæt nøglen i miljøet før opstart, eksempelvis i terminalen:

```bash
export SECRET_KEY="$(uv run python -c 'import secrets; print(secrets.token_hex(32))')"
uv run flask --app backend run --port 5001
```

Gem aldrig nøglen i Git. Ved HTTPS sættes også `COOKIE_SECURE=1`. Logout rydder klientens cookie; løsningen har endnu ikke serverbaseret tilbagekaldelse af kopierede sessionscookies.


## Administration

Brugere med rollen `admin` kan læse henvendelser, ændre opfølgningsstatus og manuelt opdatere optagede investorpladser i Streamlit. Flask kontrollerer adminrollen ved hvert request.

Se [adminvejledningen](docs/admin.md) for endpoints, filer, afprøvning og klargøring af en lokal adminkonto. Ingen adminkonto oprettes automatisk, og ændring af opfølgningsstatus reserverer ingen pladser.

## Bed om at blive kontaktet

Log ind, vælg **Se projekt**, og udfyld formularen **Bed om at blive kontaktet**. En henvendelse er uforpligtende og reserverer ingen plads. Der kan gemmes én henvendelse pr. bruger pr. projekt.

Kontaktoplysningerne opdaterer din brugerprofil. Hvis du ændrer e-mail, skal den nye e-mail bruges ved næste login. Kvitteringen vises på skærmen. Efter gemning forsøges også separate e-mails til investoren og Fargin Investment; en mailfejl sletter ikke henvendelsen.

`tests/test_inquiries.py` tester API, loginbeskyttelse, validering, dubletter, samlet gemning og uændret pladsantal. En Streamlit-test gennemfører indsendelsen via en rigtig Flask-testserver med en midlertidig database.


## E-mail med Resend

Se [mailvejledningen](docs/email.md) for miljøvariabler, test og fejlhåndtering. Kopiér `.env.example` lokalt og konfigurer `RESEND_API_KEY`, `RESEND_FROM_EMAIL` og `FARGIN_EMAIL`. Uden opsætning gemmes henvendelser fortsat, men der sendes ingen mails.
