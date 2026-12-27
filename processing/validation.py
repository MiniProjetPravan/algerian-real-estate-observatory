"""Validate outputs and write a measured before-and-after report."""

import pandas as pd


def validate(before, final, removed, wilayas, communes, links=None):
    def require(condition, message):
        if not condition:
            raise ValueError(message)

    require(len(before) == len(final) + len(removed), "Record accounting mismatch")
    require(final.record_id.is_unique, "Duplicate record IDs")
    require(not final.loc[final.source.eq("lkeria"), "listing_id"].dropna().duplicated().any(), "Repeated Lkeria IDs")
    require(not final.loc[final.source.ne("lkeria"), before.columns].drop(columns=["record_id", "source_file", "source_row"]).duplicated().any(), "Repeated supplied attributes")
    for col in ["raw_price", "raw_area", "price_dzd", "surface_m2", "price_per_m2_dzd", "monthly_rent_per_m2_dzd"]:
        require(final[col].dropna().gt(0).all(), f"Nonpositive {col}")
    require(final.wilaya_id.dropna().isin(wilayas.id).all(), "Unknown wilaya ID")
    require(final.commune_id.dropna().isin(communes.id).all(), "Unknown commune ID")
    joined = final.dropna(subset=["commune_id"])
    require(joined.commune_id.map(communes.set_index("id").wilaya_id).eq(joined.wilaya_id).all(), "Commune/wilaya mismatch")
    require(final.loc[final.price_placeholder, "price_dzd"].isna().all(), "Placeholder used as valid price")
    matched = set(links.record_id) if links is not None else set()
    require(final.loc[final.source.eq("real_estate") & ~final.record_id.isin(matched), ["price_dzd", "surface_m2"]].isna().all().all(), "Unverified units converted")
    require(final.latitude.dropna().between(-90, 90).all() and final.longitude.dropna().between(-180, 180).all(), "Invalid coordinates")
    require(final.transaction_type.isin(["sale", "rental", "unknown"]).all(), "Invalid transaction type")


def count_table(title, series):
    lines = [f"### {title}", "", "| Category | Records |", "|---|---:|"]
    lines += [f"| {key} | {value:,} |" for key, value in series.items()]
    return lines + [""]


def report(before, final, removed, natives, reference, path):
    duplicates = removed.removal_reason.ne("nonpositive_price_or_area").sum()
    invalid = len(removed) - duplicates
    lines = ["# Phase 2 — Data processing report", "", "## Actual execution results", "",
             "| Metric | Before | After |", "|---|---:|---:|",
             f"| Property observations | {len(before):,} | {len(final):,} |",
             f"| Repeated observations under deduplication rules | {duplicates:,} | 0 |",
             f"| Nonpositive price/area after duplicate filtering | {invalid:,} | 0 |",
             f"| Distinct raw wilaya codes | {before.wilaya_code_raw.nunique()} | {final.wilaya_code_raw.nunique()} |",
             f"| Distinct raw commune labels | {before.commune_raw.nunique()} | {final.commune_raw.nunique()} |",
             f"| Reference wilaya IDs (including candidate codes) | 0 | {final.wilaya_id.nunique()} |",
             f"| Reference commune IDs | 0 | {final.commune_id.nunique()} |", "",
             "All validation checks passed. Source row references are retained in both accepted and removed records. Raw input files remain intact.", "",
             "## Source counts and distinct types", "", "| Source | Before | After |", "|---|---:|---:|"]
    for source in before.source.unique():
        lines.append(f"| {source} | {before.source.eq(source).sum():,} | {final.source.eq(source).sum():,} |")
    lines += ["", "| Raw property type | Before | After |", "|---|---:|---:|"]
    for key in sorted(set(before.property_type_raw.dropna().astype(str)) | set(final.property_type_raw.dropna().astype(str))):
        lines.append(f"| {key} | {before.property_type_raw.astype(str).eq(key).sum():,} | {final.property_type_raw.astype(str).eq(key).sum():,} |")
    lines += [""] + count_table("Standardized property types", final.property_type.fillna("unknown").value_counts())
    lines += count_table("Removed records by reason", removed.removal_reason.value_counts())
    lines += count_table("Transaction groups", final.transaction_type.value_counts())
    lines += count_table("Geographic join status", final.geo_match_status.value_counts())
    lines += count_table("Geographic coverage by wilaya", final.wilaya_name.fillna("unmatched").value_counts())
    lines += ["## Missing values", "", "Before counts below refer to the aligned input schema before deduplication/cleaning and geographic enrichment. `—` means the output field did not exist at that stage.", "", "| Column | Before | After |", "|---|---:|---:|"]
    for col in final.columns:
        prior = f"{before[col].isna().sum():,}" if col in before else "—"
        lines.append(f"| {col} | {prior} | {final[col].isna().sum():,} |")
    lines += ["", "### Native inputs", ""]
    for name, frame in natives:
        lines.append(f"- `{name}` — {len(frame):,} records. Missing by column: " + ", ".join(f"{col}={n}" for col, n in frame.isna().sum().items()) + ".")
    lines += ["", "## Flags and derived variables", ""]
    for flag in ["price_outlier", "area_outlier", "extreme_price_screen", "price_placeholder", "inconsistent_land_rooms", "invalid_characteristics", "cross_source_duplicate_candidate"]:
        lines.append(f"- `{flag}` — {final[flag].eq(True).sum():,} flagged, {final[flag].isna().sum():,} unassessed.")
    lines += [f"- Sale price per square metre available for {final.price_per_m2_dzd.notna().sum():,} records.",
              f"- Monthly rent per square metre available for {final.monthly_rent_per_m2_dzd.notna().sum():,} records.", "",
              "## Decisions and remaining limitations", "",
              "- Exact repeated source attributes are treated as duplicate candidates and collapsed, with excluded rows retained in the audit CSV. Lkeria observations share a stable listing ID across snapshots; the original canonical records and earliest expansion captures are preserved. Matching supplied Kaggle signatures and stable Lkeria IDs are linked without double counting. Ambiguous signatures are audited; other candidates are flagged rather than deleted. The supplied files may represent different or synthetic populations.",
              "- House prices use the documented column units (DZD and m²), but the price basis, transaction type, coded property types, score definitions and geographic code semantics are undocumented. Their provider code joins are marked `candidate_code`; use those only provisionally. The second CSV retains unknown raw units. Rows matched to annonces_final have standardized sale prices and surfaces based on the user-confirmed export and recorded provenance links. Other original amounts remain raw. No centime conversion was needed for the observed inputs; explicitly labeled centimes would be divided by 100.",
              "- Lkeria sale cards without a suffix are interpreted as total asking prices, per-m² amounts are preserved as rates, and monthly rental amounts retain their month basis. A literal 1 DZD asking value is flagged as a potential placeholder and excluded from derived prices. Land room counts are flagged and nulled where inconsistent. No expensive record was removed for price magnitude alone.",
              "- Log-scale 1.5×IQR flags are calculated within source, raw property type, transaction type, basis and units, with at least ten positive values and nonzero IQR. Sparse groups are unassessed. An additional numerical screen above one billion identifies possible extreme values, including amounts in unknown units.",
              "- Geographic joins use normalized exact names, verified parent relationships, unique global commune matches when no wilaya is given, and two explicit Lkeria Alger spelling variants (Haraoua/Herraoua and Douera/Douira). Unmatched or ambiguous locations are retained. Coordinates describe administrative reference entities. The reference vintage is 58 wilayas. The API snapshot has no population or density data. The separate supplied historical population and commune/economic context are matched and audited; construction dates remain unavailable and observed building age is preserved.",
              "- Sale, rental and unknown transactions have separate local exports. The unknown group and records with unresolved price/area units need provenance verification before quantitative price comparisons.",
              f"- Geographic source snapshot: `{reference}` (Open Admin Data, see the Phase 1 acquisition report for attribution).", "",
              "## Phase 3 readiness", "", "The structured, validated dataset and traceable source/audit records are available. Analyses must select verified units, comparable price bases and suitable geographic match confidence. Confirm the supplied files' provenance before relying on them for market inference.", ""]
    path.write_text("\n".join(lines), encoding="utf-8")
