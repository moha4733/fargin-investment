# Fargin Investment

Python-eksamensprojekt på datamatikeruddannelsen, udviklet af to studerende.

Fargin Investment er en fiktiv ejendomsinvesteringsplatform. Investorer skal kunne logge ind, se et ejendomsprojekt i Hvidovre og indsende en uforpligtende interesseformular. Administratoren (JM) skal kunne følge op på henvendelser og manuelt opdatere antallet af ledige investorpladser.

## Status

Den indledende planlægning og pakkestruktur er oprettet. En minimal Flask-backend kan startes og svarer på `GET /api/health`. En minimal Streamlit-side kan teste forbindelsen til backenden gennem httpx. SQLite kan initialiseres med fire tabeller og et fiktivt eksempelprojekt. Login og øvrige funktioner er endnu ikke implementeret.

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

Installer projektets dependencies med `uv sync`. Det opretter et lokalt virtuelt miljø i `.venv/` og bruger versionerne fra `uv.lock`.

## Opret den lokale database

Kør fra projektets rodmappe efter `uv sync`:

```bash
uv run flask --app backend init-db
```

Kommandoen opretter `instance/fargin.sqlite`, kører `backend/schema.sql` og indlæser `backend/seed.sql`. Hver udvikler har sin egen lokale database; databasefilen er udelukket fra Git.

Kommandoen kan køres igen uden at slette data eller duplikere eksempelprojektet. Den ændrer ikke eksisterende tabeldefinitioner, hvis schemaet senere ændres.

## Test

```bash
uv run python -m pytest
uv run ruff check backend frontend tests
uv run ruff format --check backend frontend tests
```

Databasetestene bruger midlertidige databaser og ændrer ikke din lokale database.

## Start backenden lokalt

Efter `uv sync` kan backenden startes fra projektets rodmappe:

```bash
uv run flask --app backend run --port 5001
```

Åbn http://127.0.0.1:5001/api/health i browseren. Svaret skal være `{"status":"ok"}`. Endpointet viser, at Flask-appen svarer; det kontrollerer endnu ikke database eller eksterne tjenester.

Stop serveren med `Ctrl+C` i terminalen.

## Start frontenden lokalt

Lad Flask køre, og åbn en anden terminal i projektets rodmappe:

```bash
uv run python -m streamlit run frontend/main.py
```

Åbn http://localhost:8501 og log ind eller opret en bruger. Loginstatus og logout vises øverst. Administratorer starter i et overblik med separate bokse til investorpladser og henvendelser; investorer ser projektoversigten.

## Planlagte endpoints

Se [API-endpoints og livekodningsrækkefølge](docs/endpoints.md). Controllerfilerne indeholder kun en import. De planlagte endpoints skal vi selv implementere under fælles livekodning.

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
