import sqlite3

from backend.db import get_db
from backend.models.user import User


def get_user_by_email(email: str) -> User | None:
    db = get_db()

    # Send emailen separat fra SQL-koden.
    row = db.execute(
        "SELECT * FROM bruger WHERE email = ?",
        (email,),
    ).fetchone()

    # Hvis ingen brugerer er fundet.
    if row is None:
        return None

    # Omdan databaserækken til User-objekt
    return User(
        navn=row["navn"],
        email=row["email"],
        password_hash=row["password_hash"],
        telefon=row["telefon"],
        rolle=row["rolle"],
        bruger_id=row["bruger_id"],
    )


def create_user(user: User) -> User:
    db = get_db()

    # Gem brugern uden id- SQLite tildeler det automatisk.
    try:
        resultat = db.execute(
            """
            INSERT INTO bruger (navn, email, password_hash, telefon, rolle)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user.navn,
                user.email,
                user.password_hash,
                user.telefon,
                user.rolle,
            ),
        )

        # Gem ændringen i databasen.
        db.commit()
    except sqlite3.IntegrityError:
        # Afslut den fejlede transaktion, før fejlen sendes til servicen.
        db.rollback()
        raise

    # Sætter ny id på objektet, og returner brugeren
    user.bruger_id = resultat.lastrowid
    return user


def get_user_by_id(bruger_id: int) -> User | None:
    # Sessionen gemmer id'et, som bruges til at hente aktuelle brugerdata.
    row = (
        get_db()
        .execute("SELECT * FROM bruger WHERE bruger_id = ?", (bruger_id,))
        .fetchone()
    )
    if row is None:
        return None
    return User(
        navn=row["navn"],
        email=row["email"],
        password_hash=row["password_hash"],
        telefon=row["telefon"],
        rolle=row["rolle"],
        bruger_id=row["bruger_id"],
    )
