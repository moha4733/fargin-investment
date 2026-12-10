from backend.db import get_db


def get_inquiries() -> list[dict]:
    # JOIN samler henvendelse, kontaktoplysninger og projekttitel.
    rows = (
        get_db()
        .execute(
            """
        SELECT h.henvendelse_id, h.projekt_id, h.status, h.oprettet_dato,
               b.navn, b.email, b.telefon, p.titel
        FROM henvendelse h
        JOIN bruger b ON b.bruger_id = h.bruger_id
        JOIN projekt p ON p.projekt_id = h.projekt_id
        ORDER BY h.oprettet_dato DESC, h.henvendelse_id DESC
        """
        )
        .fetchall()
    )
    return [dict(row) for row in rows]


def get_projects() -> list[dict]:
    # Admin skal også kunne se lukkede projekter og projekter uden henvendelser.
    rows = (
        get_db()
        .execute(
            "SELECT projekt_id, titel, status, pladser_i_alt, optagede_pladser "
            "FROM projekt ORDER BY projekt_id"
        )
        .fetchall()
    )
    return [dict(row) for row in rows]


def update_inquiry_status(inquiry_id: int, status: str) -> bool:
    db = get_db()
    with db:
        result = db.execute(
            "UPDATE henvendelse SET status = ? WHERE henvendelse_id = ?",
            (status, inquiry_id),
        )
    return result.rowcount == 1


def get_project(project_id: int) -> dict | None:
    row = (
        get_db()
        .execute(
            "SELECT projekt_id, pladser_i_alt, optagede_pladser FROM projekt WHERE projekt_id = ?",
            (project_id,),
        )
        .fetchone()
    )
    return dict(row) if row is not None else None


def update_occupied_places(project_id: int, occupied: int) -> bool:
    db = get_db()
    with db:
        # Betingelsen beskytter også, hvis projektet ændres efter valideringen.
        result = db.execute(
            "UPDATE projekt SET optagede_pladser = ? "
            "WHERE projekt_id = ? AND ? BETWEEN 0 AND pladser_i_alt",
            (occupied, project_id, occupied),
        )
    return result.rowcount == 1
