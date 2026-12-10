from backend.repositories import admin_repository


class AdminItemNotFoundError(Exception):
    """Henvendelsen eller projektet findes ikke."""


def get_overview() -> dict:
    return {
        "inquiries": admin_repository.get_inquiries(),
        "projects": admin_repository.get_projects(),
    }


def change_inquiry_status(inquiry_id: int, status) -> None:
    # Status handler om opfølgning og ændrer aldrig investorpladserne.
    if not isinstance(status, str) or status not in ("ny", "kontaktet", "afsluttet"):
        raise ValueError("Status skal være ny, kontaktet eller afsluttet.")
    if not admin_repository.update_inquiry_status(inquiry_id, status):
        raise AdminItemNotFoundError("Henvendelsen findes ikke.")


def change_occupied_places(project_id: int, occupied) -> None:
    # type(...) afviser også bool: True skal ikke tælle som én plads.
    if type(occupied) is not int:
        raise ValueError("Antal optagede pladser skal være et heltal.")
    project = admin_repository.get_project(project_id)
    if project is None:
        raise AdminItemNotFoundError("Projektet findes ikke.")
    if not 0 <= occupied <= project["pladser_i_alt"]:
        raise ValueError(f"Antallet skal være mellem 0 og {project['pladser_i_alt']}.")
    if not admin_repository.update_occupied_places(project_id, occupied):
        if admin_repository.get_project(project_id) is None:
            raise AdminItemNotFoundError("Projektet findes ikke.")
        raise ValueError("Projektets pladser er ændret. Hent oversigten igen.")
