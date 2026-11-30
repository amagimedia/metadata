#!/usr/bin/env python3
"""Convert ebu_ContentGenreCS_amgext.ttl to docs/csv/genres.csv."""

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

SOURCE = skos_path("ebu_ContentGenreCS_amgext.ttl")
OUTPUT = csv_path("genres.csv")
TYPE = ebucore_type("Genre")


def main() -> None:
    g = load_graph(SOURCE)
    rows = []
    for subject in iter_typed_subjects(g, TYPE):
        label = get_english_text(g, subject, SKOS_PREF_LABEL)
        if not label:
            continue
        rows.append((uri_code(subject), label))
    rows.sort(key=lambda r: dotted_numeric_sort_key(r[0]))
    write_csv(OUTPUT, ["code", "label"], rows)
    print(f"Wrote {OUTPUT} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
