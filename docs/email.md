# E-mail efter en henvendelse

## Rækkefølge og ansvar

1. Inquiry-servicen validerer henvendelsen.
2. Repositoryet gemmer kontaktdata og henvendelse og afslutter transaktionen.
3. `email_service.py` forsøger en kvittering til investorens e-mail.
4. Samme service forsøger en separat besked til Fargin Investment, også hvis kvitteringen fejlede.
5. API'et returnerer 201 for den gemte henvendelse og oplyser mailstatus separat.

Der bruges almindelig tekst og httpx til [Resends Send Email API](https://resend.com/docs/api-reference/emails/send-email). Der tilføjes ingen dependency. API'et bruger felterne `from`, `to`, `subject` og `text` samt en Bearer API-nøgle.

Investorens mail bekræfter projekt, reference og at henvendelsen er uforpligtende uden reservation eller betaling. Virksomhedens mail indeholder reference, projekt og kontaktoplysninger, så JM kan følge op. Password og password-hash indgår aldrig.

## Lokal opsætning

Kopiér `.env.example` til `.env`, og udfyld lokalt:

```text
RESEND_API_KEY='din-rigtige-noegle'
RESEND_FROM_EMAIL='Fargin Investment <afsender@dit-domaene.dk>'
FARGIN_EMAIL='jeres-modtageradresse@dit-domaene.dk'
```

Brug en afsender, som din Resend-konto tillader; opsæt et verificeret afsenderdomæne til rigtig afsendelse. Testkonti kan have modtagerbegrænsninger. Brug kun adresser, I selv har godkendt til testen.

`.env` er udelukket fra Git. Del aldrig nøglen i chat, commits eller screenshots. Flask indlæser ikke automatisk denne fil i vores opsætning; eksportér variablerne i terminalen før opstart. For en `.env` med shell-kompatible værdier (som eksemplet ovenfor):

```bash
set -a
source .env
set +a
uv run flask --app backend run --port 5001
```

Genstart Flask efter ændring af miljøvariabler. Hvis mailopsætningen mangler, gemmes henvendelsen stadig; mailstatus bliver `not_configured`.

## Svar, fejl og opfølgning

Eksempel på feltet `email_status` i svaret fra `POST /api/inquiries`:

```json
{"investor": "accepted", "fargin": "failed"}
```

- `accepted`: Resend har accepteret mailen og returneret et id. Det garanterer ikke levering til indbakken.
- `failed`: HTTP-fejl, timeout, forbindelsesfejl eller ugyldigt svar. Ved timeout kan Resend have accepteret mailen, selv om vi ikke fik svaret.
- `not_configured`: API-nøgle, afsender eller modtager mangler.

Streamlit viser fortsat kvitteringen for gemning. Hvis investorens mail ikke er bekræftet accepteret, vises en særskilt besked om, at henvendelsen allerede er gemt og ikke skal indsendes igen.

Mailfejl logges med henvendelses-id og modtagertype (`investor` eller `fargin`), uden API-nøgle eller kontaktdata. Henvendelsen bevarer status `ny`, så den kan følges op gennem adminpanelet fra PR #13, når den er integreret. Mailstatus er ikke et nyt databasefelt og vises ikke i adminpanelet i dette trin.

Løsningen sender synkront efter gemning og har ingen baggrundskø, webhooks eller automatisk genafsendelse. Et processtop efter gemning kan derfor efterlade en henvendelse uden mail. Opfølgning sker via den gemte henvendelse og logs. En dubletindsendelse giver 409 og sender ikke mails igen.

## Tests

`tests/test_inquiry_emails.py` simulerer Resend og kontrollerer rækkefølge, separate modtagere, delvise fejl, timeout, manglende opsætning, ugyldigt svar og bevarede data. Tests bruger en separat SQLite-forbindelse til at bekræfte commit før afsendelse. `tests/conftest.py` fjerner mailmiljøvariabler under test, så jeres rigtige nøgle ikke bruges. Ingen rigtige mails sendes i testene.

Denne branch bygger videre på `feat/inquiry-form` (PR #12), da den oprindelige main endnu ikke indeholder indsendelsesfunktionen.
