"""Environment-based MySQL connection management."""

import os
import re
from contextlib import contextmanager

import pymysql
from dotenv import load_dotenv

from acquisition.common import ROOT


def settings():
    load_dotenv(ROOT / ".env", override=False)
    name = os.getenv("DB_NAME", "algerian_real_estate")
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", name):
        raise ValueError("DB_NAME must be a valid simple MySQL identifier")
    user, password = os.getenv("DB_USER"), os.getenv("DB_PASSWORD")
    if not user or not password:
        raise ValueError("Set DB_USER and DB_PASSWORD in the local .env or environment")
    return {"host": os.getenv("DB_HOST", "127.0.0.1"), "port": int(os.getenv("DB_PORT", "3306")),
            "user": user, "password": password, "database": name, "charset": "utf8mb4",
            "connect_timeout": 10, "read_timeout": 60, "write_timeout": 60, "autocommit": False}


@contextmanager
def connection(select_database=True):
    options = settings()
    if not select_database:
        options.pop("database")
    client = pymysql.connect(**options)
    try:
        yield client
    except Exception:
        client.rollback()
        raise
    finally:
        client.close()


def initialize():
    name = settings()["database"]
    sql = (ROOT / "database" / "schema.sql").read_text(encoding="utf-8")
    sql = sql.replace("`algerian_real_estate`", f"`{name}`")
    with connection(select_database=False) as client, client.cursor() as cursor:
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()[0]
        if "mariadb" in version.lower() or int(version.split(".")[0]) < 8:
            raise RuntimeError("MySQL 8.0 or newer is required")
        for statement in sql.split(";"):
            if statement.strip():
                cursor.execute(statement)
        client.commit()
    return version
