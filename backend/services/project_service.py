from backend.repositories.project_repository import (
    get_open_project_by_id,
    get_open_projects,
)


# Beregner ledige pladser og vælger felterne til projektoversigten.
def list_projects() -> list[dict[str, int | str]]:
    projects = get_open_projects()
    result = []

    for project in projects:
        ledige_pladser = project.pladser_i_alt - project.optagede_pladser

        result.append(
            {
                "project_id": project.project_id,
                "title": project.title,
                "beliggenhed": project.beliggenhed,
                "minimum_ore": project.minimum_ore,
                "pladser_i_alt": project.pladser_i_alt,
                "ledige_pladser": ledige_pladser,
            }
        )
    return result


# Vælger felterne til detaljevisningen for ét projekt.
def get_project_details(project_id: int) -> dict[str, int | str] | None:
    project = get_open_project_by_id(project_id)

    if project is None:
        return None

    ledige_pladser = project.pladser_i_alt - project.optagede_pladser

    return {
        "project_id": project.project_id,
        "title": project.title,
        "beliggenhed": project.beliggenhed,
        "beskrivelse": project.beskrivelse,
        "minimum_ore": project.minimum_ore,
        "loebetid_maaneder": project.lobetid_maaneder,
        "pladser_i_alt": project.pladser_i_alt,
        "ledige_pladser": ledige_pladser,
        "afkastscenarie": project.afkastscenarie,
        "risici": project.ricisi,
        "salgsvilkaar": project.salgvilkaar,
    }
