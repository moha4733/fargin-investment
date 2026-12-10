from backend.db import get_db


# Finder det første førbillede til hvert projektkort.
def get_project_cover_paths() -> dict[int, str]:
    rows = (
        get_db()
        .execute(
            """
        SELECT projekt_id, filsti
        FROM projektbillede
        WHERE billede_id IN (
            SELECT MIN(billede_id)
            FROM projektbillede
            WHERE billedtype = 'grund'
            GROUP BY projekt_id
        )
        """
        )
        .fetchall()
    )
    return {row["projekt_id"]: row["filsti"] for row in rows}


# Viser førbilleder først, derefter eftervisualiseringer og til sidst plantegninger.
def get_project_images(project_id: int) -> list[dict[str, str]]:
    rows = (
        get_db()
        .execute(
            """
        SELECT filsti, billedtype, alt_tekst
        FROM projektbillede
        WHERE projekt_id = ?
        ORDER BY CASE
            WHEN billedtype = 'grund' THEN 0
            WHEN filsti LIKE '%/efter.%' THEN 1
            ELSE 2
        END, billede_id
        """,
            (project_id,),
        )
        .fetchall()
    )
    return [dict(row) for row in rows]
