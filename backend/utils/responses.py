"""Consistent JSON responses and safe serialization."""

import math
from datetime import date, datetime, timezone
from decimal import Decimal

import numpy as np
import pandas as pd
from flask import jsonify


class ApiError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def json_value(value):
    if value is pd.NA or value is pd.NaT:
        return None
    if isinstance(value, dict):
        return {str(key): json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_value(item) for item in value]
    if isinstance(value, np.generic):
        return json_value(value.item())
    if isinstance(value, Decimal):
        return json_value(float(value)) if value.is_finite() else None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, datetime):
        # MySQL DATETIME values were stored as UTC during Phase 3.
        return value.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z") if value.tzinfo is None else value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    if isinstance(value, date):
        return value.isoformat()
    return value


def response(data, filters=None, **metadata):
    return jsonify(json_value({"data": data, "meta": {"filters": filters or {}, **metadata}, "error": None}))


def error_response(status, code, message):
    return jsonify({"data": None, "meta": {"filters": {}}, "error": {"code": code, "message": message}}), status
