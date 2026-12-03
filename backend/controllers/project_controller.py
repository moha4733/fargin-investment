from flask import Blueprint, jsonify, session

from backend.services.project_service import list_projects

project_bp = Blueprint("project", __name__, url_prefix="/api/projects")


# Viser projektoversigten for brugere med en aktiv session.
@project_bp.get("")
def get_projects():
    if session.get("bruger_id") is None:
        return {"error": "Du skal være logget ind "}, 401

    return jsonify(list_projects()), 200
