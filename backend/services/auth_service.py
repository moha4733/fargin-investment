import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash

from backend.models.user import User
from backend.repositories.user_repository import (
    create_user,
    get_user_by_email,
    get_user_by_id,
)


# En særskilt fejl gør det muligt for controlleren at svare med HTTP 409.
class EmailAlreadyExistsError(ValueError):
    pass


def register_user(navn, email, password, telefon=None) -> User:
    # Obligatoriske felter skal være tekst og må ikke være tomme.
    for felt, vaerdi in [
        ("Navn", navn),
        ("E-mail", email),
        ("Password", password),
    ]:
        if not isinstance(vaerdi, str) or not vaerdi.strip():
            raise ValueError(f"{felt} skal udfyldes.")

    # Fjern mellemrum omkring navn og e-mail.
    navn = navn.strip()
    email = email.strip().lower()

    # En enkel kontrol af e-mailens opbygning.
    if email.count("@") != 1 or any(tegn.isspace() for tegn in email):
        raise ValueError("E-mailen er ugyldig.")

    lokal_del, domaene = email.split("@")
    if not lokal_del or not domaene:
        raise ValueError("E-mailen er ugyldig.")

    # Projektets foreløbige passwordregel er mindst 8 tegn.
    if len(password) < 8:
        raise ValueError("Password skal indeholde mindst 8 tegn.")

    # Telefon er valgfrit, men skal være tekst, hvis det angives.
    if telefon is not None:
        if not isinstance(telefon, str):
            raise ValueError("Telefonnummer skal være tekst.")
        telefon = telefon.strip() or None

    # Undgå at oprette en bruger med en eksisterende e-mail.
    if get_user_by_email(email) is not None:
        raise EmailAlreadyExistsError("E-mailen er allerede registreret.")

    # Opret brugerobjektet med et hashed password.
    user = User(
        navn=navn,
        email=email,
        password_hash=generate_password_hash(password),
        telefon=telefon,
        rolle="investor",
    )

    # Repositoryet gemmer brugeren og tildeler objektet database-id'et.
    try:
        return create_user(user)
    except sqlite3.IntegrityError as error:
        # En anden registrering kan have gemt samme e-mail efter vores opslag.
        if get_user_by_email(email) is not None:
            raise EmailAlreadyExistsError(
                "E-mailen er allerede registreret."
            ) from error
        raise


class AuthenticationError(Exception):
    """Brugeren er ikke logget ind, eller loginoplysningerne er forkerte."""


def login_user(email, password) -> User:
    # Kontrollér input, før vi slår brugeren op.
    if not isinstance(email, str) or not email.strip():
        raise ValueError("E-mail skal udfyldes.")
    if not isinstance(password, str) or not password.strip():
        raise ValueError("Password skal udfyldes.")

    user = get_user_by_email(email.strip().lower())
    if user is None or not check_password_hash(user.password_hash, password):
        # Samme besked afslører ikke, om e-mailen findes.
        raise AuthenticationError("Forkert e-mail eller password.")
    return user


def get_current_user(bruger_id) -> User:
    # Hent rollen fra databasen, så den altid er opdateret.
    if type(bruger_id) is not int:
        raise AuthenticationError("Du skal logge ind.")
    user = get_user_by_id(bruger_id)
    if user is None:
        raise AuthenticationError("Du skal logge ind.")
    return user
