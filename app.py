"""Application factory and local development entry point for Phase 5."""

import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, request, render_template
from werkzeug.exceptions import HTTPException

from acquisition.common import ROOT, configure_logging
from backend.routes import analytics, health, properties, prediction
from backend.utils.responses import ApiError, error_response


def positive_setting(name, default, maximum):
    value = int(os.getenv(name, str(default)))
    if not 1 <= value <= maximum:
        raise ValueError(f"{name} must be between 1 and {maximum}")
    return value


def create_app(config=None):
    load_dotenv(ROOT / ".env", override=False)
    # Vercel function deployments have a read-only application directory.
    configure_logging("backend", file_logging=not bool(os.getenv("VERCEL")))
    app = Flask(__name__, template_folder=str(ROOT / "templates"), static_folder=str(ROOT / "static"))
    app.config.update(API_MAX_LIMIT=positive_setting("API_MAX_LIMIT", 100, 100),
                      API_CORRELATION_LIMIT=positive_setting("API_CORRELATION_LIMIT", 40000, 50000),
                      RESULTS_DIR=ROOT / "results", MODELS_DIR=ROOT / "models")
    if config:
        app.config.update(config)
    app.config["RESULTS_DIR"] = Path(app.config["RESULTS_DIR"])
    app.register_blueprint(health.bp)
    app.register_blueprint(properties.bp)
    app.register_blueprint(analytics.bp)
    app.register_blueprint(prediction.bp)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.errorhandler(ApiError)
    def api_error(exc):
        return error_response(exc.status, exc.code, exc.message)

    @app.errorhandler(HTTPException)
    def http_error(exc):
        messages = {400: "Invalid request.", 404: "Resource not found.", 405: "Method not allowed.", 500: "An internal server error occurred."}
        result, status = error_response(exc.code, exc.name.lower().replace(" ", "_"), messages.get(exc.code, exc.name + "."))
        for name, value in exc.get_headers():
            if name.lower() not in {"content-type", "content-length"}:
                result.headers[name] = value
        return result, status

    @app.errorhandler(Exception)
    def internal_error(exc):
        # Record the error class without logging SQL arguments, credentials or private paths.
        app.logger.error("Unhandled backend error: %s", type(exc).__name__)
        return error_response(500, "internal_error", "An internal server error occurred.")

    @app.after_request
    def log_request(result):
        if request.path.startswith("/api/"):
            result.headers["Cache-Control"] = "no-store"
            result.headers["X-Content-Type-Options"] = "nosniff"
            app.logger.info("%s %s %s", request.method, request.endpoint or "unmatched", result.status_code)
        return result

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host=os.getenv("APP_HOST", "127.0.0.1"), port=positive_setting("APP_PORT", 5000, 65535), debug=False)
