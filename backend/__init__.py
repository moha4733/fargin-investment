from pathlib import Path

from flask import Flask

from backend.controllers.project_controller import project_bp
from backend.db import close_db, init_db_command


def create_app() -> Flask:
    # Opret Flask-appen. __name__ fortæller Flask, hvilket modul den tilhører.
    app = Flask(__name__)

    # Gem den lokale database i instance/, som er udelukket fra Git.
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    app.config["DATABASE"] = str(Path(app.instance_path) / "fargin.sqlite")
    # Luk forbindelsen automatisk, når Flask er færdig med opgaven.
    app.teardown_appcontext(close_db)
    # Registrér init-db, så vi kan oprette databasen fra terminalen.
    app.cli.add_command(init_db_command)
    app.register_blueprint(project_bp)

    # Et GET-request til denne adresse kalder health().
    @app.get("/api/health")
    def health() -> dict[str, str]:
        # Flask omdanner dictionary til JSON og svarer med HTTP 200.
        return {"status": "ok"}

    # Returnér appen, så Flask kan starte den.
    return app
