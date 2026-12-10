from backend.repositories.project_image_repository import (
    get_project_cover_paths,
    get_project_images,
)
from backend.repositories.project_repository import (
    get_open_project_by_id,
    get_open_projects,
)


# Beregner ledige pladser og vælger felterne til projektoversigten.
def list_projects() -> list[dict[str, int | str | None]]:
    projects = get_open_projects()
    forsidebilleder = get_project_cover_paths()
    result = []

    for project in projects:
        ledige_pladser = project.pladser_i_alt - project.optagede_pladser

        result.append(
            {
                "project_id": project.project_id,
                "title": project.title,
                "beliggenhed": project.beliggenhed,
                "beskrivelse": project.beskrivelse,
                "minimum_ore": project.minimum_ore,
                "forventet_afkast_promille": project.forventet_afkast_promille,
                "pladser_i_alt": project.pladser_i_alt,
                "ledige_pladser": ledige_pladser,
                "forsidebillede": forsidebilleder.get(project.project_id),
            }
        )
    return result


# Vælger felterne til detaljevisningen for ét projekt.
def get_project_details(
    project_id: int,
) -> dict[str, int | str | list[dict[str, str]]] | None:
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
        "forventet_afkast_promille": project.forventet_afkast_promille,
        "pladser_i_alt": project.pladser_i_alt,
        "ledige_pladser": ledige_pladser,
        "afkastscenarie": project.afkastscenarie,
        "risici": project.ricisi,
        "salgsvilkaar": project.salgvilkaar,
        "billeder": get_project_images(project_id),
    }
