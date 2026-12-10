PRAGMA foreign_keys = ON;

BEGIN;

CREATE TABLE IF NOT EXISTS bruger (
    bruger_id INTEGER PRIMARY KEY,
    navn TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    telefon TEXT,
    password_hash TEXT NOT NULL,
    rolle TEXT NOT NULL DEFAULT 'investor'
        CHECK (rolle IN ('investor', 'admin'))
);

CREATE TABLE IF NOT EXISTS projekt (
    projekt_id INTEGER PRIMARY KEY,
    titel TEXT NOT NULL,
    beliggenhed TEXT NOT NULL,
    beskrivelse TEXT NOT NULL,
    minimum_ore INTEGER NOT NULL CHECK (minimum_ore > 0),
    -- Forventet årligt afkast i promille, fx 42 = 4,2 %.
    forventet_afkast_promille INTEGER NOT NULL CHECK (forventet_afkast_promille > 0),
    pladser_i_alt INTEGER NOT NULL CHECK (pladser_i_alt > 0),
    optagede_pladser INTEGER NOT NULL DEFAULT 0
        CHECK (optagede_pladser BETWEEN 0 AND pladser_i_alt),
    afkastscenarie TEXT NOT NULL,
    risici TEXT NOT NULL,
    salgsvilkaar TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'kladde'
        CHECK (status IN ('kladde', 'aabent', 'lukket'))
);

CREATE TABLE IF NOT EXISTS henvendelse (
    henvendelse_id INTEGER PRIMARY KEY,
    bruger_id INTEGER NOT NULL REFERENCES bruger(bruger_id),
    projekt_id INTEGER NOT NULL REFERENCES projekt(projekt_id),
    status TEXT NOT NULL DEFAULT 'ny'
        CHECK (status IN ('ny', 'kontaktet', 'afsluttet')),
    oprettet_dato TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (bruger_id, projekt_id)
);

CREATE TABLE IF NOT EXISTS projektbillede (
    billede_id INTEGER PRIMARY KEY,
    projekt_id INTEGER NOT NULL REFERENCES projekt(projekt_id),
    filsti TEXT NOT NULL,
    billedtype TEXT NOT NULL
        CHECK (billedtype IN ('grund', 'planlagt_byggeri')),
    alt_tekst TEXT NOT NULL
);

COMMIT;