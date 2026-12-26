"""Health and connectivity endpoint."""

from flask import Blueprint, request

from backend.services.db import cursor
from backend.utils.filters import check_parameters
from backend.utils.responses import response

bp = Blueprint("health", __name__, url_prefix="/api")


@bp.get("/health")
def health():
    check_parameters(request.args, set())
    with cursor() as db:
        db.execute("SELECT 1 AS ok")
        db.fetchone()
    return response({"backend": "ok", "database": "ok"}, mode="dynamic")
