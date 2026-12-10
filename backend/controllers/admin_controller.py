from flask import Blueprint, request, session

from backend.services.admin_service import (
    AdminItemNotFoundError,
    change_inquiry_status,
    change_occupied_places,
    get_overview,
)
from backend.services.auth_service import AuthenticationError, get_current_user

bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@bp.before_request
def require_admin():
    # Denne kontrol kører før ALLE endpoints i dette Blueprint.
    # Rollen hentes fra databasen, aldrig fra JSON eller en gammel cookie.
    try:
        user = get_current_user(session.get("bruger_id"))
    except AuthenticationError as error:
        return {"error": str(error)}, 401
    if user.rolle != "admin":
        return {"error": "Kun administratorer har adgang."}, 403
    return None


@bp.get("/inquiries")
def list_inquiries():
    # Projektlisten gør det muligt at ændre pladser uden henvendelser.
    return get_overview(), 200


@bp.patch("/inquiries/<int:inquiry_id>")
def update_inquiry(inquiry_id: int):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {"error": "Du skal sende et JSON-objekt."}, 400
    try:
        change_inquiry_status(inquiry_id, data.get("status"))
    except ValueError as error:
        return {"error": str(error)}, 400
    except AdminItemNotFoundError as error:
        return {"error": str(error)}, 404
    return {"message": "Opfølgningsstatus er gemt."}, 200


@bp.patch("/projects/<int:project_id>/places")
def update_places(project_id: int):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {"error": "Du skal sende et JSON-objekt."}, 400
    try:
        change_occupied_places(project_id, data.get("optagede_pladser"))
    except ValueError as error:
        return {"error": str(error)}, 400
    except AdminItemNotFoundError as error:
        return {"error": str(error)}, 404
    return {"message": "Antal optagede pladser er gemt."}, 200
