import os
import secrets
from pathlib import Path

from flask import Flask

from backend.controllers.admin_controller import bp as admin_bp
from backend.controllers.auth_controller import bp as auth_bp
from backend.controllers.inquiry_controller import bp as inquiry_bp
from backend.controllers.project_controller import project_bp
from backend.db import close_db, init_db_command, make_admin_command


def create_app() -> Flask:
    # Opret Flask-appen. __name__ fortæller Flask, hvilket modul den tilhører.
    app = Flask(__name__)

    # Nøglen underskriver session-cookien. Lokal fallback skifter ved genstart.
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    # Slå Secure til, når appen kører med HTTPS.
    app.config["SESSION_COOKIE_SECURE"] = os.environ.get("COOKIE_SECURE") == "1"

    # Resend kræver ingen ekstra pakke: vi bruger httpx og miljøvariabler.
    app.config["RESEND_API_KEY"] = os.environ.get("RESEND_API_KEY", "")
    app.config["RESEND_FROM_EMAIL"] = os.environ.get("RESEND_FROM_EMAIL", "")
    app.config["FARGIN_EMAIL"] = os.environ.get("FARGIN_EMAIL", "")

    # Gem den lokale database i instance/, som er udelukket fra Git.
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    app.config["DATABASE"] = str(Path(app.instance_path) / "fargin.sqlite")
    # Luk forbindelsen automatisk, når Flask er færdig med opgaven.
    app.teardown_appcontext(close_db)
    # Registrér init-db, så vi kan oprette databasen fra terminalen.
    app.cli.add_command(init_db_command)
    # Registrér make-admin, så en administrator kan oprettes fra terminalen.
    app.cli.add_command(make_admin_command)
    app.register_blueprint(project_bp)

    # Registrér auth-controlleren, så Flask kan finde registrerings-endpointet.
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(inquiry_bp)

    # Et GET-request til denne adresse kalder health().
    @app.get("/api/health")
    def health() -> dict[str, str]:
        # Flask omdanner dictionary til JSON og svarer med HTTP 200.
        return {"status": "ok"}

    # Returnér appen, så Flask kan starte den.
    return app
