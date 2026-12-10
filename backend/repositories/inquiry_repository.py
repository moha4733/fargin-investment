from backend.db import get_db


def inquiry_exists(bruger_id: int, projekt_id: int) -> bool:
    row = (
        get_db()
        .execute(
            "SELECT 1 FROM henvendelse WHERE bruger_id = ? AND projekt_id = ?",
            (bruger_id, projekt_id),
        )
        .fetchone()
    )
    return row is not None


def create_inquiry(bruger_id, projekt_id, navn, email, telefon) -> int:
    db = get_db()
    # Begge ændringer gemmes samlet. Ved fejl rulles begge tilbage.
    with db:
        db.execute(
            "UPDATE bruger SET navn = ?, email = ?, telefon = ? WHERE bruger_id = ?",
            (navn, email, telefon, bruger_id),
        )
        result = db.execute(
            "INSERT INTO henvendelse (bruger_id, projekt_id) VALUES (?, ?)",
            (bruger_id, projekt_id),
        )
    # Vi ændrer aldrig projektets pladsantal her.
    return result.lastrowid
