"""Dynamic descriptive endpoints and explicitly scoped Phase 4 snapshots."""

from flask import Blueprint, request, current_app, send_from_directory, url_for

from backend.services import analytics as service
from backend.services import phase4
from backend.utils.filters import check_parameters, choice, integer, parse_filters
from backend.utils.responses import ApiError, response

bp = Blueprint("analytics", __name__, url_prefix="/api")
PRICE_SCOPE = "Original DZD amounts, original raw unknown-unit amounts and known sale/rental prices are aggregated separately. Advertised values and extreme flags are retained."
SNAPSHOT_SCOPE = "Phase 4 audited analysis snapshot; independent of live REST filters."


def dynamic(data, filters, **meta):
    return response(data, filters, mode="dynamic", price_scope=PRICE_SCOPE,
                    reference_url=url_for("analytics.summary"), **meta)


@bp.get("/statistics")
def statistics():
    filters = parse_filters(request.args)
    return dynamic(service.statistics(filters), filters)


@bp.get("/analysis/geographic")
def geographic():
    filters = parse_filters(request.args, extra={"level"})
    level = choice(request.args.get("level", "wilaya"), "level", {"wilaya", "commune"})
    return dynamic({"level": level, "groups": service.grouped(filters, level)}, filters,
                   geography_scope="Provider reference IDs; candidate and unresolved matches are counted separately in each group.")


@bp.get("/analysis/surface")
def surface():
    filters = parse_filters(request.args, extra={"point_limit", "population"})
    limit = integer(request.args.get("point_limit", "200"), "point_limit", 1, 500)
    groups, points, total, fit = service.surface_analysis(filters, limit, choice(request.args["population"], "population", phase4.POPULATIONS) if "population" in request.args else None)
    return dynamic({"groups": groups, "points": points, "fit": fit}, filters,
                   points={"total": total, "returned": len(points), "limit": limit, "truncated": total > len(points), "order": "record_id"})


@bp.get("/analysis/property-types")
def property_types():
    filters = parse_filters(request.args)
    return dynamic({"groups": service.grouped(filters, "property_type")}, filters)


@bp.get("/analysis/characteristics")
def characteristics():
    filters = parse_filters(request.args, extra={"characteristic"})
    characteristic = choice(request.args.get("characteristic", "rooms"), "characteristic", set(service.CHARACTERISTICS))
    return dynamic({"characteristic": characteristic, "groups": service.grouped(filters, characteristic=characteristic)}, filters)


@bp.get("/analysis/correlations")
def correlations():
    filters = parse_filters(request.args, extra={"population"})
    population = choice(request.args["population"], "population", phase4.POPULATIONS) if "population" in request.args else None
    data, mode = phase4.correlation_results(filters, population)
    return response(data, filters, mode=mode, population=population or "all", method="Pairwise Spearman with at least three complete observations",
                    scope=SNAPSHOT_SCOPE if mode == "precomputed" else "Descriptive correlations in filtered Phase 4 cohort definitions; no new hypothesis tests.")


@bp.get("/hypotheses")
def hypotheses():
    check_parameters(request.args, set())
    return response(phase4.artifact("active_hypotheses.json"), mode="precomputed", scope="Three active tests on confirmed sales: total prices and advertised land rates; independent of live REST filters.")


@bp.get("/analysis/summary")
def summary():
    check_parameters(request.args, set())
    audit = phase4.artifact("verification.json")
    data = {"statistics": phase4.artifact("statistics.json"), "figures": [{"name": name, "url": url_for("analytics.figure", name=name)} for name in phase4.FIGURES],
            "verification": {key: audit.get(key) for key in ("status", "database_rows", "reproduction_byte_identical")}}
    return response(data, mode="precomputed", scope=SNAPSHOT_SCOPE)


@bp.get("/analysis/figures/<name>")
def figure(name):
    check_parameters(request.args, set())
    if name not in phase4.FIGURES:
        raise ApiError(404, "not_found", "Analysis figure not found.")
    return send_from_directory(current_app.config["RESULTS_DIR"] / "figures", name, mimetype="image/png")


@bp.get("/map")
def map_data():
    filters = parse_filters(request.args, extra={"level"})
    level = choice(request.args.get("level", "wilaya"), "level", {"wilaya", "commune"})
    locations, unmapped = service.map_locations(filters, level)
    return dynamic({"level": level, "locations": locations, "unmapped_observations": unmapped}, filters,
                   coordinate_scope="Administrative reference points, not individual property coordinates.")


@bp.get("/context")
def context():
    check_parameters(request.args,set())
    return response(service.context())
