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

    # Sætter ny id på objektet, og returner brugeren
    user.bruger_id = resultat.lastrowid
    return user
