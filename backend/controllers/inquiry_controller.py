from flask import Blueprint, request, session

from backend.services.auth_service import AuthenticationError, get_current_user
from backend.services.inquiry_service import (
    InquiryConflictError,
    ProjectNotFoundError,
    submit_inquiry,
)

bp = Blueprint("inquiries", __name__, url_prefix="/api/inquiries")


@bp.post("")
def create_inquiry():
    # Stol på sessionen, ikke et bruger-id sendt af klienten.
    try:
        user = get_current_user(session.get("bruger_id"))
    except AuthenticationError as error:
        return {"error": str(error)}, 401

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {"error": "Du skal sende et JSON-objekt."}, 400
    try:
        inquiry_id, email_status = submit_inquiry(
            user.bruger_id,
            data.get("projekt_id"),
            data.get("navn"),
            data.get("email"),
            data.get("telefon"),
        )
    except ValueError as error:
        return {"error": str(error)}, 400
    except ProjectNotFoundError as error:
        return {"error": str(error)}, 404
    except InquiryConflictError as error:
        return {"error": str(error)}, 409

    # 201 handler om gemningen. Mailstatus oplyses separat.
    return {
        "henvendelse_id": inquiry_id,
        "email_status": email_status,
        "message": "Tak! Din henvendelse er gemt. Vi kontakter dig. "
        "Henvendelsen er uforpligtende og reserverer ikke en plads.",
    }, 201
