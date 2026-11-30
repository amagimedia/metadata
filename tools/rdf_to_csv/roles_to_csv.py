#!/usr/bin/env python3
"""Convert ebu_RoleCodeCS_amgext.rdf to docs/csv/roles.csv."""

from __future__ import annotations

from rdf_csv_utils import (
    SKOS_PREF_LABEL,
    csv_path,
    dotted_numeric_sort_key,
    ebucore_type,
    get_english_text,
    iter_typed_subjects,
    load_graph,
    skos_path,
    uri_code,
    write_csv,
)

SOURCE = skos_path("ebu_RoleCodeCS_amgext.rdf")
OUTPUT = csv_path("roles.csv")
TYPE = ebucore_type("Role")
# Skip Role Undefined (_0), matching ratings skip of default _0
SKIPPED_CODES = frozenset({"0"})


def main() -> None:
    g = load_graph(SOURCE)
    rows = []
    for subject in iter_typed_subjects(g, TYPE):
        code = uri_code(subject)
        if code in SKIPPED_CODES:
            continue
        label = get_english_text(g, subject, SKOS_PREF_LABEL)
        if not label:
            continue
        rows.append((code, label))
    rows.sort(key=lambda r: dotted_numeric_sort_key(r[0]))
    write_csv(OUTPUT, ["code", "label"], rows)
    print(f"Wrote {OUTPUT} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
