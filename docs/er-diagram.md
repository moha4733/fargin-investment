# ER-diagram for Fargin Investment

![ER-diagram med de fire tabeller Bruger, Projekt, Henvendelse og Projektbillede og deres kardinaliteter](er-diagram.png)

## Kardinaliteter

I diagrammet betyder `1` præcis én, og `0..*` betyder nul eller mange.

| Relation | Fra den ene side | Fra den anden side |
|---|---|---|
| Bruger og henvendelse | En bruger kan sende nul eller mange henvendelser. | En henvendelse er sendt af præcis én bruger. |
| Projekt og henvendelse | Et projekt kan modtage nul eller mange henvendelser. | En henvendelse vedrører præcis ét projekt. |
| Projekt og projektbillede | Et projekt kan have nul eller mange billeder. | Et billede tilhører præcis ét projekt. |

`HENVENDELSE` forbinder brugere og projekter i en mange-til-mange-relation. De to fremmednøgler er obligatoriske. Med `UNIQUE(bruger_id, projekt_id)` kan samme bruger kun have én henvendelse pr. projekt.

## De tre normalformer

1. **1NF – én værdi pr. felt.** Hvert projektbillede har sin egen række. Vi opbevarer ét telefonnummer i brugerprofilen, og feltet er valgfrit.
2. **2NF – afhængighed af hele nøglen.** I `HENVENDELSE` gælder status og oprettelsesdato den konkrete kombination af bruger og projekt. Brugerens navn afhænger kun af brugeren, og minimumsbeløbet kun af projektet. De ligger derfor i hver sin tabel.
3. **3NF – ingen indirekte afhængighed gennem et felt uden for nøglen.** En henvendelse kopierer ikke brugerens e-mail eller projektets titel. De hentes via fremmednøglerne, så en ændring kun skal foretages ét sted. Adminpanelet viser brugerens aktuelle kontaktoplysninger.

## Forretningsregler

- Minimumsinvesteringen gemmes som et helt antal øre.
- Det forventede årlige afkast gemmes i promille i `forventet_afkast_promille`, fx 42 = 4,2 %. Den forventede udbetaling om året beregnes som minimum × afkast.
- Ledige pladser beregnes som `pladser_i_alt - optagede_pladser`. Antallet af optagede pladser må ligge mellem nul og antallet af pladser i alt.
- En henvendelse reserverer ingen plads. En administrator hos Fargin Investment opdaterer pladsantallet efter godkendelse.
- Et afkastscenarie beskriver et regneeksempel for det fiktive projekt.
