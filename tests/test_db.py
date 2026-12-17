import sqlite3

import pytest

from backend import create_app
from backend.db import get_db


# En fixture forbereder en frisk app og midlertidig database til hver test.
@pytest.fixture
def app(tmp_path):
    app = create_app()
    # tmp_path leveres af pytest, så vores rigtige database ikke berøres.
    app.config.update(TESTING=True, DATABASE=str(tmp_path / "test.sqlite"))
    result = app.test_cli_runner().invoke(args=["init-db"])
    # Exitkode 0 betyder, at kommandoen lykkedes.
    assert result.exit_code == 0, result.output
    return app


def test_init_db_preserves_existing_data(app):
    # Kontrollér tabeller og eksempeldata; kør derefter init-db igen.
    with app.app_context():
        db = get_db()
        tables = {
            row["name"]
            for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        }
        assert tables == {"bruger", "projekt", "henvendelse", "projektbillede"}
        project = db.execute("SELECT * FROM projekt WHERE projekt_id = 5").fetchone()
        assert project["minimum_ore"] == 75000000
        assert project["forventet_afkast_promille"] == 42
        assert project["pladser_i_alt"] - project["optagede_pladser"] == 6
        # Denne ændring skal bevares, når init-db køres igen.
        db.execute("UPDATE projekt SET optagede_pladser = 6 WHERE projekt_id = 5")
        db.commit()
        projekter_foer = (
            get_db().execute("SELECT * FROM projekt ORDER BY projekt_id").fetchall()
        )
    result = app.test_cli_runner().invoke(args=["init-db"])
    assert result.exit_code == 0, result.output
    with app.app_context():
        rows = get_db().execute("SELECT * FROM projekt ORDER BY projekt_id").fetchall()
        assert rows == projekter_foer
        assert rows[0]["optagede_pladser"] == 6


def test_connection_lifecycle_and_foreign_keys(app):
    # app_context giver testen adgang til Flask uden et HTTP-request.
    with app.app_context():
        db = get_db()
        assert get_db() is db
        assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    # Forbindelsen skal være lukket, når vi forlader app_context.
    with pytest.raises(sqlite3.ProgrammingError):
        db.execute("SELECT 1")
    with app.app_context():
        assert get_db() is not db
        assert get_db().execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_constraints_and_inquiry_does_not_reserve_place(app):
    # Opret testdata, og kontrollér at en henvendelse ikke optager en plads.
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO bruger (navn, email, password_hash) VALUES (?, ?, ?)",
            ("Test", "test@example.com", "test-only-placeholder"),
        )
        db.execute("INSERT INTO henvendelse (bruger_id, projekt_id) VALUES (1, 5)")
        db.commit()
        assert (
            db.execute(
                "SELECT optagede_pladser FROM projekt WHERE projekt_id = 5"
            ).fetchone()[0]
            == 4
        )
        # Databasen skal afvise dubletter, ugyldige relationer og værdier.
        invalid_queries = [
            "INSERT INTO henvendelse (bruger_id, projekt_id) VALUES (1, 5)",
            "INSERT INTO henvendelse (bruger_id, projekt_id) VALUES (999, 5)",
            "INSERT INTO henvendelse (bruger_id, projekt_id) VALUES (1, 999)",
            "UPDATE projekt SET optagede_pladser = 11 WHERE projekt_id = 5",
            "UPDATE projekt SET minimum_ore = 0 WHERE projekt_id = 5",
            "UPDATE bruger SET rolle = 'ukendt' WHERE bruger_id = 1",
        ]
        for query in invalid_queries:
            # Testen består kun, hvis SQLite afviser den ugyldige SQL.
            with pytest.raises(sqlite3.IntegrityError):
                db.execute(query)
            db.rollback()


def test_health_still_works(app):
    # Databaseopsætningen må ikke ødelægge vores eksisterende endpoint.
    response = app.test_client().get("/api/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok"}


def test_project_details_requires_login(app):
    response = app.test_client().get("/api/projects/5")
    assert response.status_code == 401
    assert response.get_json() == {"error": "Du skal være logget ind"}


def test_project_details_returns_fields_for_open_project(app):
    app.config["SECRET_KEY"] = "kun-til-test"
    client = app.test_client()
    with client.session_transaction() as session:
        session["bruger_id"] = 1

    response = client.get("/api/projects/5")
    assert response.status_code == 200
    with app.app_context():
        db = get_db()
        row = db.execute("SELECT * FROM projekt WHERE projekt_id = 5").fetchone()
        billeder = db.execute(
            "SELECT filsti, billedtype, alt_tekst FROM projektbillede WHERE projekt_id = 5 ORDER BY billede_id"
        ).fetchall()

    assert len(billeder) == 3

    assert response.get_json() == {
        "project_id": 5,
        "title": "Fra slidt murstensejendom til moderne byhus",
        "beliggenhed": "Esbjerg",
        "beskrivelse": row["beskrivelse"],
        "minimum_ore": 75000000,
        "forventet_afkast_promille": 42,
        "pladser_i_alt": 10,
        "ledige_pladser": 6,
        "afkastscenarie": row["afkastscenarie"],
        "risici": row["risici"],
        "salgsvilkaar": row["salgsvilkaar"],
        "billeder": [dict(billede) for billede in billeder],
    }


def test_project_details_returns_404_for_missing_and_closed_project(app):
    app.config["SECRET_KEY"] = "kun-til-test"
    client = app.test_client()
    with client.session_transaction() as session:
        session["bruger_id"] = 1

    with app.app_context():
        db = get_db()
        db.execute("UPDATE projekt SET status = 'lukket' WHERE projekt_id = 5")
        db.commit()

    for project_id in (5, 99999):
        response = client.get(f"/api/projects/{project_id}")
        assert response.status_code == 404
        assert response.get_json() == {"error": "Projektet blev ikke fundet"}


def test_init_db_migrates_loebetid_to_forventet_afkast(tmp_path):
    # En database fra før ændringen har løbetid og gamle minimumsbeløb.
    app = create_app()
    app.config.update(TESTING=True, DATABASE=str(tmp_path / "gammel.sqlite"))
    with sqlite3.connect(app.config["DATABASE"]) as db:
        db.executescript(
            """
            CREATE TABLE projekt (
                projekt_id INTEGER PRIMARY KEY,
                titel TEXT NOT NULL,
                beliggenhed TEXT NOT NULL,
                beskrivelse TEXT NOT NULL,
                minimum_ore INTEGER NOT NULL CHECK (minimum_ore > 0),
                loebetid_maaneder INTEGER NOT NULL CHECK (loebetid_maaneder > 0),
                pladser_i_alt INTEGER NOT NULL CHECK (pladser_i_alt > 0),
                optagede_pladser INTEGER NOT NULL DEFAULT 0,
                afkastscenarie TEXT NOT NULL,
                risici TEXT NOT NULL,
                salgsvilkaar TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'kladde'
            );
            INSERT INTO projekt VALUES (5, 'Gammel', 'Esbjerg', 'Tekst', 17500000,
                36, 10, 7, 'Gammelt scenarie', 'Risiko', 'Vilkår', 'aabent');
            """
        )
    db.close()

    result = app.test_cli_runner().invoke(args=["init-db"])
    assert result.exit_code == 0, result.output

    with app.app_context():
        project = (
            get_db().execute("SELECT * FROM projekt WHERE projekt_id = 5").fetchone()
        )
    # sqlite3.Row tjekker værdier med "in", så kolonnenavne kræver keys().
    assert "loebetid_maaneder" not in project.keys()  # noqa: SIM118
    assert project["forventet_afkast_promille"] == 42
    assert project["minimum_ore"] == 75000000
    # Administratorens pladsantal bevares.
    assert project["optagede_pladser"] == 7


def test_make_admin_gives_existing_user_admin_role(app):
    client = app.test_client()
    response = client.post(
        "/api/auth/register",
        json={
            "navn": "Underviser",
            "email": "underviser@example.com",
            "password": "TestPassword123!",
        },
    )
    assert response.status_code == 201

    runner = app.test_cli_runner()
    result = runner.invoke(args=["make-admin", "Underviser@Example.com"])
    assert result.exit_code == 0, result.output

    with app.app_context():
        rolle = (
            get_db()
            .execute(
                "SELECT rolle FROM bruger WHERE email = ?", ("underviser@example.com",)
            )
            .fetchone()["rolle"]
        )
    assert rolle == "admin"

    ukendt = runner.invoke(args=["make-admin", "findes-ikke@example.com"])
    assert ukendt.exit_code != 0
    assert "Ingen bruger" in ukendt.output
