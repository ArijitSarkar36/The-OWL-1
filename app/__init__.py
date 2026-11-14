"""Flask application factory, CSRF protection, and global handlers."""

import hmac
import logging
import secrets
from typing import Any

from flask import Flask, abort, render_template, request, session
from mysql.connector import Error as MySQLError

from config import Config
from app.db import close_db


def _ensure_csrf_token() -> str:
    """Return the active session CSRF token, creating one if absent."""
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_hex(32)
        session["_csrf_token"] = token
    return token


def create_app(config_object: type[Config] | Any = Config) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_object)

    if not app.logger.handlers:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        )

    app.teardown_appcontext(close_db)

    @app.context_processor
    def inject_template_globals() -> dict[str, Any]:
        return {
            "csrf_token": _ensure_csrf_token,
            "default_targets": app.config.get("DEFAULT_DAILY_TARGETS", {}),
        }

    @app.before_request
    def verify_csrf_on_write() -> None:
        if not app.config.get("CSRF_ENABLED", True):
            return
        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            session_token = session.get("_csrf_token")
            submitted_token = request.form.get("csrf_token") or request.headers.get("X-CSRFToken")
            if not session_token or not submitted_token:
                abort(400)
            if not hmac.compare_digest(str(session_token), str(submitted_token)):
                abort(400)

    @app.after_request
    def apply_security_headers(response):
        # Prevent cached private pages from rendering when using browser Back after logout.
        if request.endpoint and not request.endpoint.startswith("static"):
            response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        return response

    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.nutrition import nutrition_bp
    from app.routes.workouts import workouts_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(nutrition_bp)
    app.register_blueprint(workouts_bp)

    @app.errorhandler(400)
    def handle_bad_request(error):
        return (
            render_template(
                "errors/404.html",
                error_code=400,
                error_title="Bad Request",
                error_message="Your session token expired or the request could not be verified. Please go back and try again.",
            ),
            400,
        )

    @app.errorhandler(403)
    def handle_forbidden(error):
        return (
            render_template(
                "errors/404.html",
                error_code=403,
                error_title="Access Denied",
                error_message="You do not have permission to view or modify this record.",
            ),
            403,
        )

    @app.errorhandler(404)
    def handle_not_found(error):
        return (
            render_template(
                "errors/404.html",
                error_code=404,
                error_title="Record Not Found",
                error_message="The requested page or record does not exist or belongs to another account.",
            ),
            404,
        )

    @app.errorhandler(MySQLError)
    def handle_db_error(error):
        app.logger.exception("Database operation failed.")
        return render_template("errors/500.html"), 500

    @app.errorhandler(500)
    def handle_server_error(error):
        app.logger.exception("Unhandled server error.")
        return render_template("errors/500.html"), 500

    return app

