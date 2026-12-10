from flask import Blueprint, jsonify, session

from backend.services.project_service import get_project_details, list_projects

project_bp = Blueprint("project", __name__, url_prefix="/api/projects")


# Viser projektoversigten for brugere med en aktiv session.
@project_bp.get("")
def get_projects():
    if session.get("bruger_id") is None:
        return {"error": "Du skal være logget ind "}, 401

    return jsonify(list_projects()), 200


# Returnerer detaljer for et åbent projekt til en bruger, der er logget ind.
@project_bp.get("/<int:project_id>")
def get_project(project_id: int):
    if session.get("bruger_id") is None:
        return {"error": "Du skal være logget ind"}, 401

    project = get_project_details(project_id)

    if project is None:
        return {"error": "Projektet blev ikke fundet"}, 404

    return project, 200
