"""One validated filter contract for every property and analytical query."""

import re
from datetime import date, datetime, time
from decimal import Decimal, InvalidOperation

from flask import current_app

from processing.transformation import TYPES, CONDITIONS, normalize
from .responses import ApiError

TYPE_LABELS = {"apartment": "Appartement", "villa": "Villa", "land": "Terrain", "commercial": "Local commercial",
               "unfinished_building": "Carcasse", "building": "Immeuble", "duplex": "Duplex", "studio": "Studio",
               "warehouse": "Hangar", "bungalow": "Bungalow", "factory": "Usine", "villa_floor": "Niveau de villa",
               "office": "Bureau", "house": "Maison",
               "house_code_0": "Appartement (estimé, 0)", "house_code_1": "Duplex (estimé, 1)",
               "house_code_2": "Villa (estimé, 2)"}
TYPE_ALIASES = {**TYPES, **{normalize(label): code for code, label in TYPE_LABELS.items()}}
FILTER_NAMES = {"wilaya", "commune", "property_type", "transaction_type", "price_basis", "source", "geo_match_status", "q",
                "min_price", "max_price", "min_surface", "max_surface", "rooms", "condition", "publication_from", "publication_to"}
SORT_COLUMNS = {"record_id": "record_id", "price": "price_dzd", "price_dzd": "price_dzd", "surface": "surface_m2",
                "surface_m2": "surface_m2", "rooms": "rooms", "publication_date": "publication_date", "collection_date": "collection_date"}
PRICE_BASES = {"total_sale", "per_m2", "per_month", "per_day", "per_night", "per_year", "per_week", "unknown"}
GEO_STATUSES = {"candidate_code", "unique_commune_name", "unmatched", "ambiguous_commune", "commune_with_wilaya", "wilaya_only_commune_unmatched"}


def invalid(message):
    raise ApiError(400, "invalid_parameter", message)


def check_parameters(args, allowed):
    for key, values in args.lists():
        if key not in allowed:
            invalid(f"Unsupported query parameter: {key}.")
        if len(values) != 1:
            invalid(f"Supply {key} only once.")


def text_value(value, key, max_length=180):
    value = value.strip()
    if not value or len(value) > max_length or any(ord(char) < 32 or ord(char) == 127 for char in value):
        invalid(f"{key} must be nonempty text of at most {max_length} characters.")
    return value


def choice(value, key, allowed):
    if value not in allowed:
        invalid(f"{key} must be one of: {', '.join(sorted(allowed))}.")
    return value


def integer(value, key, minimum, maximum):
    if not re.fullmatch(r"[0-9]{1,10}", str(value)):
        invalid(f"{key} must be an integer between {minimum} and {maximum}.")
    result = int(value)
    if not minimum <= result <= maximum:
        invalid(f"{key} must be between {minimum} and {maximum}.")
    return result


def number(value, key, maximum):
    if len(value) > 50 or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value):
        invalid(f"{key} must be a nonnegative decimal number.")
    try:
        result = Decimal(value)
    except InvalidOperation:
        invalid(f"{key} must be a nonnegative decimal number.")
    if result > maximum or result.as_tuple().exponent < -6:
        invalid(f"{key} exceeds the supported range or six decimal places.")
    return result


def day(value, key):
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            raise ValueError
        result = date.fromisoformat(value)
        if result.year < 1000:
            raise ValueError
        return result
    except ValueError:
        invalid(f"{key} must be a valid date in YYYY-MM-DD format (year 1000 or later).")


def canonical_code(value, key, aliases):
    value = text_value(value, key, 80)
    if value.casefold() == "unknown":
        return "unknown"
    canonical = aliases.get(normalize(value), value.lower())
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,49}", canonical):
        invalid(f"{key} must be a known label or a canonical identifier.")
    return canonical


def parse_filters(args, extra=()):
    check_parameters(args, FILTER_NAMES | set(extra))
    values = {}
    for key in FILTER_NAMES.intersection(args):
        raw = args[key]
        if key in {"wilaya", "commune", "q"}:
            values[key] = text_value(raw, key)
        elif key == "property_type":
            values[key] = canonical_code(raw, key, TYPE_ALIASES)
        elif key == "condition":
            values[key] = canonical_code(raw, key, CONDITIONS)
        elif key == "transaction_type":
            token = {"vente": "sale", "location": "rental"}.get(raw.lower(), raw.lower())
            values[key] = choice(token, key, {"sale", "rental", "unknown"})
        elif key == "price_basis":
            values[key] = choice(raw, key, PRICE_BASES)
        elif key == "source":
            values[key] = canonical_code(raw, key, {})
        elif key == "geo_match_status":
            values[key] = choice(raw, key, GEO_STATUSES)
        elif key == "rooms":
            values[key] = integer(raw, key, 0, 32767)
        elif key.startswith("publication_"):
            values[key] = day(raw, key)
        else:
            values[key] = number(raw, key, Decimal("999999999999999999999999" if "price" in key else "999999999999999999"))
    for low, high in [("min_price", "max_price"), ("min_surface", "max_surface"), ("publication_from", "publication_to")]:
        if low in values and high in values and values[low] > values[high]:
            invalid(f"{low} must not exceed {high}.")
    # Stable order keeps SQL parameter order reproducible and makes metadata easy to compare.
    return dict(sorted(values.items()))


def pagination(args):
    maximum = current_app.config["API_MAX_LIMIT"]
    page = integer(args.get("page", "1"), "page", 1, 1_000_000)
    limit = integer(args.get("limit", str(min(20, maximum))), "limit", 1, maximum)
    sort = choice(args.get("sort", "record_id"), "sort", set(SORT_COLUMNS))
    order = choice(args.get("order", "asc"), "order", {"asc", "desc"})
    return page, limit, SORT_COLUMNS[sort], order


def where(filters):
    """Build predicates exclusively from fixed SQL templates and bound values."""
    conditions, params = [], []
    simple = {"property_type": "type_code", "condition": "property_condition", "transaction_type": "transaction_type",
              "price_basis": "price_basis", "source": "source_code", "geo_match_status": "geo_match_status", "rooms": "rooms"}
    ranges = {"min_price": ("price_dzd", ">="), "max_price": ("price_dzd", "<="),
              "min_surface": ("surface_m2", ">="), "max_surface": ("surface_m2", "<=")}
    for key, value in filters.items():
        if key == "q":
            # LIKE wildcards in user search remain literal; all terms are bound parameters.
            term = "%" + value.replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%"
            columns = ("record_id", "listing_id", "source_code", "type_code", "property_type_raw", "wilaya_raw", "commune_raw")
            alternatives = [f"p.{column} LIKE %s ESCAPE '!'" for column in columns]
            params.extend([term] * len(columns))
            for table, identifier in [("wilayas", "wilaya_id"), ("communes", "commune_id")]:
                alternatives.append(f"p.{identifier} IN (SELECT {identifier} FROM {table} WHERE name_en LIKE %s ESCAPE '!' OR name_local LIKE %s ESCAPE '!')")
                params.extend((term, term))
            conditions.append("(" + " OR ".join(alternatives) + ")")
        elif key in {"wilaya", "commune"}:
            table, id_column = ("wilayas", "wilaya_id") if key == "wilaya" else ("communes", "commune_id")
            # Match both the provider ID and documented names, including Arabic names.
            conditions.append(f"p.{id_column} IN (SELECT g.{id_column} FROM {table} g WHERE g.{id_column}=%s OR g.name_en=%s OR g.name_local=%s)")
            params.extend([value, value, value])
        elif key == "source":
            conditions.append("(p.source_code=%s OR EXISTS (SELECT 1 FROM property_source_links pl WHERE pl.record_id=p.record_id AND pl.source_code=%s))")
            params.extend([value,value])
        elif key in simple:
            column = simple[key]
            if value == "unknown" and key in {"property_type", "condition", "price_basis"}:
                conditions.append(f"p.{column} IS NULL")
            else:
                conditions.append(f"p.{column}=%s")
                params.append(value)
        elif key in ranges:
            column, operator = ranges[key]
            conditions.append(f"p.{column}{operator}%s")
            params.append(value)
        else:
            operator = ">=" if key == "publication_from" else "<="
            conditions.append(f"p.publication_date{operator}%s")
            params.append(datetime.combine(value, time.min if key == "publication_from" else time.max))
    return " AND ".join(conditions) or "1=1", tuple(params)
