#!/usr/bin/env python3
"""Convert amagi_ebu_PartTypeCS.ttl to docs/csv/segment_types.csv."""

from __future__ import annotations

from rdf_csv_utils import (
    SKOS_ALT_LABEL,
    SKOS_DEFINITION,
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

SOURCE = skos_path("amagi_ebu_PartTypeCS.ttl")
OUTPUT = csv_path("segment_types.csv")
TYPE = ebucore_type("Part_Type")


def main() -> None:
    g = load_graph(SOURCE)
    rows = []
    for subject in iter_typed_subjects(g, TYPE):
        label = get_english_text(g, subject, SKOS_PREF_LABEL)
        if not label:
            continue
        rows.append(
            (
                uri_code(subject),
                label,
                get_english_text(g, subject, SKOS_ALT_LABEL, strict=True),
                get_english_text(g, subject, SKOS_DEFINITION),
            )
        )
    rows.sort(key=lambda r: dotted_numeric_sort_key(r[0]))
    write_csv(OUTPUT, ["code", "label", "alternate_label", "definition"], rows)
    print(f"Wrote {OUTPUT} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
