"""Reuse the Phase 3 connection and translate availability failures."""

from contextlib import contextmanager

import pymysql
from flask import current_app

from database.connection import connection
from backend.utils.responses import ApiError


@contextmanager
def cursor(server_side=False):
    opened = False
    try:
        cursor_type = pymysql.cursors.SSDictCursor if server_side else pymysql.cursors.DictCursor
        with connection() as client, client.cursor(cursor_type) as db_cursor:
            opened = True
            yield db_cursor
    except (pymysql.OperationalError, pymysql.InterfaceError) as exc:
        current_app.logger.warning("MySQL unavailable (%s)", type(exc).__name__)
        raise ApiError(503, "database_unavailable", "The database is temporarily unavailable.") from exc
    except ValueError as exc:
        if opened:
            raise
        current_app.logger.warning("MySQL configuration unavailable")
        raise ApiError(503, "database_unavailable", "The database is temporarily unavailable.") from exc
