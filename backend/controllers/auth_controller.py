from flask import Blueprint, request, session

from backend.services.auth_service import (
    AuthenticationError,
    EmailAlreadyExistsError,
    get_current_user,
    login_user,
    register_user,
)

# Saml auth-endpoints under den fælles adresse /api/auth.
bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.post("/register")
def register():
    # Læs JSON. Ugyldig eller manglende JSON giver None.
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {"error": "Du skal sende et JSON-objekt."}, 400

    try:
        # Servicen håndterer validering, password-hashing og oprettelse.
        # Rolle og id læses ikke fra input; kunden kan ikke vælge dem.
        user = register_user(
            navn=data.get("navn"),
            email=data.get("email"),
            password=data.get("password"),
            telefon=data.get("telefon"),
        )
    except EmailAlreadyExistsError as error:
        # 409 betyder konflikt med en bruger, der allerede findes.
        return {"error": str(error)}, 409
    except ValueError as error:
        # 400 betyder, at input skal rettes.
        return {"error": str(error)}, 400

    # 201 betyder oprettet. Password og hash sendes aldrig tilbage.
    return {
        "message": "Brugeren er oprettet.",
        "user": {"navn": user.navn, "email": user.email, "rolle": user.rolle},
    }, 201


@bp.post("/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {"error": "Du skal sende et JSON-objekt."}, 400

    # Fjern en eventuel tidligere session, før et nyt login forsøges.
    session.clear()
    try:
        user = login_user(data.get("email"), data.get("password"))
    except ValueError as error:
        return {"error": str(error)}, 400
    except AuthenticationError as error:
        return {"error": str(error)}, 401

    # Flask underskriver en cookie. Gem kun bruger-id, aldrig password.
    session["bruger_id"] = user.bruger_id
    return {
        "message": "Du er logget ind.",
        "user": {"navn": user.navn, "email": user.email, "rolle": user.rolle},
    }, 200


@bp.get("/me")
def me():
    try:
        user = get_current_user(session.get("bruger_id"))
    except AuthenticationError as error:
        session.clear()
        return {"error": str(error)}, 401
    # Returnér aktuelle profiloplysninger uden hash eller password.
    return {
        "user": {
            "navn": user.navn,
            "email": user.email,
            "telefon": user.telefon,
            "rolle": user.rolle,
        }
    }, 200


@bp.post("/logout")
def logout():
    try:
        get_current_user(session.get("bruger_id"))
    except AuthenticationError as error:
        session.clear()
        return {"error": str(error)}, 401

    # Logout rydder HTTP-sessionen; der er ingen databaseændring.
    session.clear()
    return {"message": "Du er logget ud."}, 200
