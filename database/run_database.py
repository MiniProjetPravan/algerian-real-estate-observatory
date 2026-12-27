"""Initialize, load twice, validate, and record actual database results."""

import argparse
import logging
from pathlib import Path

from acquisition.common import ROOT, configure_logging, write_json
from .connection import initialize, settings
from .load_data import load, reference_directory, snapshot
from .validate import validate, test_constraints


def fmt(value):
    if value is None:
        return "Unknown / NULL"
    if isinstance(value, int):
        return f"{value:,}"
    if hasattr(value, "as_tuple"):
        return f"{value:,.2f}"
    return str(value)


def table(lines, records):
    if not records:
        lines.extend(["No rows returned.", ""])
        return
    cols = list(records[0])
    lines += ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(fmt(row[col]) for col in cols) + " |" for row in records]
    lines.append("")


def report(metrics, first_counts, second_counts, reference, path):
    lines = ["# Phase 3 — MySQL database report", "", "## Schema design", "",
             "The database uses normalized InnoDB tables and the `property_details` view. The expansion adds property_source_links, wilaya_population, commune_context and economic_indicators. `properties` references `data_sources`, `property_types`, `wilayas` and `communes`. A composite commune/wilaya foreign key prevents inconsistent geographic assignments. The source listing ID pair, source file/row pair and processed record ID are unique. Property observations retain source values, verified DZD and m² values, dates, attributes and quality flags. Geographic names and coordinates reside in the reference tables. The supplied population table describes 2008, and commune/economic files provide separate contextual indicators with unverified provenance. No population density is fabricated.", "",
             "```mermaid", "erDiagram", "    DATA_SOURCES ||--o{ PROPERTIES : supplies", "    DATA_SOURCES ||--o{ WILAYAS : references", "    DATA_SOURCES ||--o{ COMMUNES : references", "    WILAYAS ||--o{ COMMUNES : contains", "    WILAYAS o|--o{ PROPERTIES : locates", "    COMMUNES o|--o{ PROPERTIES : locates", "    PROPERTY_TYPES o|--o{ PROPERTIES : classifies", "```", "",
             "Keys use provider IDs or processed record IDs; monetary and surface values use fixed precision DECIMAL, flags use nullable booleans, and dates use UTC DATETIME. Filtering indexes cover location/type/price, commune/type, transaction/basis/price and type/surface. Unknown values are stored as SQL NULL, including unknown property types and foreign keys. No extra daira table is needed because only the provider parent reference is used for commune traceability.", "",
             "## Execution results", "",
             f"- MySQL version: {metrics['mysql_version']}.", f"- Database: `{settings()['database']}`; credentials supplied through local environment configuration (port {settings()['port']}).",
             f"- Geographic source: `{reference.name}`.", "- Initialization and both full imports completed successfully in separate transactions.", "- Every persisted column compared successfully against the input values at schema precision.", "",
             "| Table | First import input | Reimport input | Actual stored rows | Missing or rejected |", "|---|---:|---:|---:|---:|"]
    for name, count in metrics["counts"].items():
        lines.append(f"| {name} | {first_counts[name]:,} | {second_counts[name]:,} | {count:,} | 0 |")
    lines += ["", "## Constraint and transaction checks", ""]
    for name, value in metrics["checks"].items():
        lines.append(f"- {name.replace('_', ' ')} — {value}.")
    lines += ["", "Unique, foreign-key and CHECK constraint tests attempted invalid changes inside transactions and rolled them back. A deliberate failure after a valid temporary update confirmed rollback restored its original value.", "",
              "## Analytical queries", "", "Both averages and medians use only records with a known price basis and transaction type. Asking prices are grouped by basis and transaction before aggregation. Unknown-unit inputs and placeholders do not enter price summaries. Sale DZD/m² and monthly rent DZD/m² remain distinct.", ""]
    for name, result in metrics["queries"].items():
        lines += [f"### {name.replace('_', ' ').title()}", "", f"Returned {len(result)} result row(s).", ""]
        if name == "filter_properties":
            lines.append("The parameterized query used an existing sale record's wilaya, type and price basis with a ±10% price range; the result set was compared with the source CSV.")
            lines += [""]
        if name in {"by_wilaya", "by_commune"}:
            lines += ["Ten largest result groups are shown below; all groups were executed and their counts validated.", ""]
        # Avoid recording individual listing URLs or source-row IDs in the Git report.
        if name != "filter_properties":
            table(lines, result[:10] if name in {"by_wilaya", "by_commune"} else result)
    lines += ["## Remaining missing values", "", "| Property column | SQL NULL records |", "|---|---:|"]
    for column, count in metrics["nulls"].items():
        if count:
            lines.append(f"| {column} | {count:,} |")
    lines += ["", "## Limitations and Phase 4 readiness", "",
              "The remaining unknown-transaction observations, unverified raw units, unresolved locations and provisional wilaya code matches are documented. Matched rows from the supplied sale export have confirmed DZD/m² units and source links. Population is historical 2008, density is unavailable. Price summaries separate bases and transaction types. Extreme advertised values remain flagged, and the means are particularly sensitive to them. The schema and SQL queries support the next phase once analytical populations and geographic confidence are selected.", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--properties", type=Path, default=ROOT / "data" / "processed" / "properties_cleaned.csv")
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--batch-size", type=int, default=500)
    args = parser.parse_args()
    configure_logging("database_run")
    try:
        reference = reference_directory(args.reference)
        tables = snapshot(args.properties, reference)
        initialize()
        first = load(tables, args.batch_size)
        validate(tables)
        second = load(tables, args.batch_size)
        metrics = validate(tables)
        metrics["checks"].update(test_constraints())
        write_json(ROOT / "logs" / "database_validation.json", json_safe(metrics))
        report(metrics, first, second, reference, ROOT / "reports" / "database_report.md")
        logging.info("Validated imports and queries: %s", metrics["counts"])
    except Exception as exc:
        # Never print credentials or connection settings. The exception class is useful for diagnosis.
        logging.error("Database pipeline failed (%s): %s", type(exc).__name__, exc)
        raise


def json_safe(value):
    if isinstance(value, dict):
        return {key: json_safe(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_safe(item) for item in value]
    if hasattr(value, "as_tuple"):
        return str(value)
    return value


if __name__ == "__main__":
    main()
