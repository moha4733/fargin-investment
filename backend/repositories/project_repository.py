from backend.db import get_db
from backend.models.project import Project


# Henter åbne projekter fra SQLite og omsætter rækkerne til Project-objekter.
def get_open_projects() -> list[Project]:
    db = get_db()

    rows = db.execute(
        """
        SELECT projekt_id, titel, beliggenhed, beskrivelse, minimum_ore,
               forventet_afkast_promille, pladser_i_alt, optagede_pladser,
               afkastscenarie, risici, salgsvilkaar, status
        FROM projekt
        WHERE status = ?
        ORDER BY projekt_id
        """,
        ("aabent",),
    ).fetchall()

    projects = []
    for row in rows:
        project = Project(
            project_id=row["projekt_id"],
            title=row["titel"],
            beliggenhed=row["beliggenhed"],
            beskrivelse=row["beskrivelse"],
            minimum_ore=row["minimum_ore"],
            forventet_afkast_promille=row["forventet_afkast_promille"],
            pladser_i_alt=row["pladser_i_alt"],
            optagede_pladser=row["optagede_pladser"],
            afkastscenarie=row["afkastscenarie"],
            ricisi=row["risici"],
            salgvilkaar=row["salgsvilkaar"],
            status=row["status"],
        )
        projects.append(project)

    return projects


# Henter ét åbent projekt ud fra dets ID.
def get_open_project_by_id(project_id: int) -> Project | None:
    db = get_db()

    row = db.execute(
        """
        SELECT projekt_id, titel, beliggenhed, beskrivelse, minimum_ore,
               forventet_afkast_promille, pladser_i_alt, optagede_pladser,
               afkastscenarie, risici, salgsvilkaar, status
        FROM projekt
        WHERE projekt_id = ? AND status = ?
        """,
        (project_id, "aabent"),
    ).fetchone()

    if row is None:
        return None

    return Project(
        project_id=row["projekt_id"],
        title=row["titel"],
        beliggenhed=row["beliggenhed"],
        beskrivelse=row["beskrivelse"],
        minimum_ore=row["minimum_ore"],
        forventet_afkast_promille=row["forventet_afkast_promille"],
        pladser_i_alt=row["pladser_i_alt"],
        optagede_pladser=row["optagede_pladser"],
        afkastscenarie=row["afkastscenarie"],
        ricisi=row["risici"],
        salgvilkaar=row["salgsvilkaar"],
        status=row["status"],
    )
