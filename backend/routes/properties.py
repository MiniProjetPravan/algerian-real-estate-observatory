"""Property, reference and source endpoints."""

from flask import Blueprint, request, url_for, send_file

from backend.services import properties as service
from backend.utils.filters import check_parameters, choice, pagination, parse_filters, text_value, SORT_COLUMNS
from backend.utils.responses import ApiError, response

bp = Blueprint("properties", __name__, url_prefix="/api")


@bp.get("/properties")
def listings():
    filters = parse_filters(request.args, extra={"page", "limit", "sort", "order"})
    page, limit, sort, order = pagination(request.args)
    rows, meta = service.listings(filters, page, limit, sort, order)
    for row in rows:
        row["detail_url"] = url_for("properties.detail", record_id=row["record_id"])
    return response(rows, filters, pagination=meta, sort={"column": sort, "order": order, "nulls": "last"}, mode="dynamic",
                    price_filter_scope="Price filters and price sorting use stored DZD amounts; consult price_basis before comparing.")


@bp.get("/properties/export.csv")
def export():
    filters = parse_filters(request.args, extra={"sort", "order"})
    sort = choice(request.args.get("sort", "record_id"), "sort", set(SORT_COLUMNS))
    order = choice(request.args.get("order", "asc"), "order", {"asc", "desc"})
    stream = service.export_csv(filters, SORT_COLUMNS[sort], order)
    return send_file(stream, mimetype="text/csv", as_attachment=True, download_name="immobilier_dz.csv")


@bp.get("/properties/<path:record_id>")
def detail(record_id):
    check_parameters(request.args, set())
    if len(record_id) > 255 or any(ord(char) < 32 for char in record_id):
        raise ApiError(400, "invalid_parameter", "Invalid record ID.")
    row = service.detail(record_id)
    if row is None:
        raise ApiError(404, "not_found", "Property record not found.")
    row["detail_url"] = url_for("properties.detail", record_id=row["record_id"])
    return response(row, mode="dynamic")


@bp.get("/wilayas")
def wilayas():
    check_parameters(request.args, set())
    rows = service.wilayas()
    return response(rows, count=len(rows), reference_vintage=f"{len(rows)}-wilaya reference", mode="dynamic")


@bp.get("/communes")
def communes():
    check_parameters(request.args, {"wilaya"})
    wilaya = text_value(request.args["wilaya"], "wilaya") if "wilaya" in request.args else None
    rows = service.communes(wilaya)
    return response(rows, {"wilaya": wilaya} if wilaya is not None else {}, count=len(rows), mode="dynamic")


@bp.get("/property-types")
def property_types():
    check_parameters(request.args, set())
    rows, unknown = service.property_types()
    return response(rows, count=len(rows), unknown_count=unknown, mode="dynamic")


@bp.get("/sources")
def sources():
    check_parameters(request.args, set())
    rows = service.sources()
    return response(rows, count=len(rows), mode="dynamic")
