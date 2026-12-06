import os

from flask import Flask, render_template

from config import Config
from database import DatabaseConnectionError, init_db
from routes import register_blueprints


def create_app(config_class=Config):
    """Application factory for the Jurassic World DBMS web application."""
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(config_class)

    init_db(app)
    register_blueprints(app)

    @app.errorhandler(DatabaseConnectionError)
    def handle_db_connection_error(exc):
        return (
            render_template(
                "error.html",
                title="Database Connection Error",
                message=str(exc),
                hint="Verify that MySQL is running and that your .env file has valid DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, and DB_NAME values.",
            ),
            503,
        )

    @app.errorhandler(404)
    def handle_not_found(exc):
        return (
            render_template(
                "error.html",
                title="404 — Sector Not Found",
                message="The requested control-room endpoint does not exist.",
                hint="Use the left navigation sidebar to return to an active park module.",
            ),
            404,
        )

    @app.errorhandler(500)
    def handle_server_error(exc):
        return (
            render_template(
                "error.html",
                title="500 — Internal System Error",
                message="An unexpected application error occurred while processing the request.",
                hint="Check the server terminal output for details.",
            ),
            500,
        )

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=app.config.get("DEBUG", False), host="0.0.0.0", port=port)
