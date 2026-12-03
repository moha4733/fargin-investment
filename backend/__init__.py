from flask import Flask


def create_app() -> Flask:
    # Opret Flask-appen. __name__ fortæller Flask, hvilket modul den tilhører.
    app = Flask(__name__)

    # Et GET-request til denne adresse kalder health().
    @app.get("/api/health")
    def health() -> dict[str, str]:
        # Flask omdanner dictionary til JSON og svarer med HTTP 200.
        return {"status": "ok"}

    # Returnér appen, så Flask kan starte den.
    return app
