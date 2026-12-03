from backend.repositories.project_repository import get_open_projects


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
