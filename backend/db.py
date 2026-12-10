import sqlite3
from pathlib import Path

import click
from flask import current_app, g
from flask.cli import with_appcontext


def get_db() -> sqlite3.Connection:
    # g er Flasks midlertidige lager under et request eller en kommando.
    # Gem forbindelsen her, så vi kan genbruge den.
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        # Gør det muligt at læse kolonner ved navn, fx row["titel"].
        g.db.row_factory = sqlite3.Row
        # SQLite kræver, at fremmednøgler aktiveres på hver forbindelse.
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(error: BaseException | None = None) -> None:
    # Flask kalder funktionen, når app-konteksten afsluttes.
    # Fjern forbindelsen fra g. Hvis den ikke findes, får vi None.
    db = g.pop("db", None)
    if db is not None:
        db.close()


def migrate_projekt_columns(db: sqlite3.Connection) -> None:
    # Ældre databaser har løbetid i stedet for forventet afkast.
    # Omdøb kolonnen; seed.sql sætter derefter de rigtige afkasttal.
    kolonner = {row["name"] for row in db.execute("PRAGMA table_info(projekt)")}
    if "loebetid_maaneder" in kolonner:
        db.execute(
            "ALTER TABLE projekt "
            "RENAME COLUMN loebetid_maaneder TO forventet_afkast_promille"
        )


# Gør funktionen til terminalkommandoen: flask --app backend init-db.
@click.command("init-db")
# Giver kommandoen adgang til appens indstillinger og g.
@with_appcontext
def init_db_command() -> None:
    """Opret tabeller og indsæt eksempelprojektet uden at slette data."""
    db = get_db()
    # SQL-filerne ligger i samme mappe som denne Python-fil.
    sql_folder = Path(__file__).parent
    try:
        # Læs og kør SQL: først tabellerne, derefter eksempelprojektet.
        db.executescript((sql_folder / "schema.sql").read_text(encoding="utf-8"))
        migrate_projekt_columns(db)
        db.executescript((sql_folder / "seed.sql").read_text(encoding="utf-8"))
        # Gem eventuelle ændringer, som endnu ikke er gemt.
        db.commit()
    except sqlite3.Error as error:
        # Fortryd ændringer i en åben transaktion; gemte data bevares.
        db.rollback()
        # Vis en kort fejlbesked i terminalen.
        raise click.ClickException(f"Databasen kunne ikke oprettes: {error}") from error
    click.echo("Databasen er klar med tabeller og eksempelprojekt.")


# Terminalkommando: flask --app backend make-admin din@email.dk
@click.command("make-admin")
@click.argument("email")
@with_appcontext
def make_admin_command(email: str) -> None:
    """Giv en allerede registreret bruger rollen admin."""
    db = get_db()
    resultat = db.execute(
        "UPDATE bruger SET rolle = ? WHERE email = ?",
        ("admin", email.strip().lower()),
    )
    db.commit()
    if resultat.rowcount == 0:
        raise click.ClickException(
            "Ingen bruger med den e-mail. Opret brugeren i Streamlit først."
        )
    click.echo(f"{email} er nu administrator.")
