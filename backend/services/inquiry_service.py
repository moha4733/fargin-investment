import sqlite3

from backend.repositories.inquiry_repository import create_inquiry, inquiry_exists
from backend.repositories.project_repository import get_open_project_by_id
from backend.repositories.user_repository import get_user_by_email
from backend.services.email_service import send_inquiry_emails


class InquiryConflictError(Exception):
    """Henvendelsen eller e-mailen findes allerede."""


class ProjectNotFoundError(Exception):
    """Projektet findes ikke eller er ikke åbent."""


def submit_inquiry(
    bruger_id, projekt_id, navn, email, telefon=None
) -> tuple[int, dict]:
    # Bruger-id kommer fra sessionen. Resten valideres før gemning.
    if type(projekt_id) is not int or projekt_id < 1:
        raise ValueError("Vælg et gyldigt projekt.")
    if not isinstance(navn, str) or not navn.strip():
        raise ValueError("Navn skal udfyldes.")
    if not isinstance(email, str) or not email.strip():
        raise ValueError("E-mail skal udfyldes.")
    email = email.strip().lower()
    if email.count("@") != 1 or any(tegn.isspace() for tegn in email):
        raise ValueError("E-mailen er ugyldig.")
    if not all(email.split("@")):
        raise ValueError("E-mailen er ugyldig.")
    if telefon is not None:
        if not isinstance(telefon, str):
            raise ValueError("Telefonnummer skal være tekst.")
        telefon = telefon.strip() or None

    project = get_open_project_by_id(projekt_id)
    if project is None:
        raise ProjectNotFoundError("Projektet findes ikke eller er ikke åbent.")
    if inquiry_exists(bruger_id, projekt_id):
        raise InquiryConflictError("Du har allerede sendt en henvendelse om projektet.")
    owner = get_user_by_email(email)
    if owner is not None and owner.bruger_id != bruger_id:
        raise InquiryConflictError("E-mailen bruges allerede af en anden bruger.")

    try:
        inquiry_id = create_inquiry(bruger_id, projekt_id, navn.strip(), email, telefon)
    except sqlite3.IntegrityError as error:
        # Databasen beskytter også mod to samtidige indsendelser.
        if inquiry_exists(bruger_id, projekt_id):
            raise InquiryConflictError(
                "Du har allerede sendt en henvendelse om projektet."
            ) from error
        owner = get_user_by_email(email)
        if owner is not None and owner.bruger_id != bruger_id:
            raise InquiryConflictError(
                "E-mailen bruges allerede af en anden bruger."
            ) from error
        raise

    # Repositoryet har committed, før nogen mail sendes.
    # Mailfejl ændrer ikke den gemte henvendelse eller opfølgningsstatus.
    email_status = send_inquiry_emails(
        inquiry_id, project.title, navn.strip(), email, telefon
    )
    return inquiry_id, email_status
