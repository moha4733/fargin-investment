# Fargin Investment

Python-eksamensprojekt på datamatikeruddannelsen, udviklet af to studerende.

Fargin Investment er en fiktiv ejendomsinvesteringsplatform. Investorer skal kunne logge ind, se et ejendomsprojekt i Hvidovre og indsende en uforpligtende interesseformular. Administratoren (JM) skal kunne følge op på henvendelser og manuelt opdatere antallet af ledige investorpladser.

## Status

Den indledende planlægning og pakkestruktur er oprettet. Applikationens funktioner er endnu ikke implementeret, og appen kan derfor ikke startes endnu.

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
