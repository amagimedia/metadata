#!/usr/bin/env python3
"""Convert ebu_ISO639_1LanguageCodeCS_resources_amgext.rdf to docs/csv/language_codes.csv."""

from __future__ import annotations

from rdf_csv_utils import (
    SKOS_PREF_LABEL,
    csv_path,
    ebucore_type,
    get_english_text,
    iter_typed_subjects,
    load_graph,
    skos_path,
    uri_code,
    write_csv,
)

SOURCE = skos_path("ebu_ISO639_1LanguageCodeCS_resources_amgext.rdf")
OUTPUT = csv_path("language_codes.csv")
TYPE = ebucore_type("Language")


def main() -> None:
    g = load_graph(SOURCE)
    rows = []
    for subject in iter_typed_subjects(g, TYPE):
        label = get_english_text(g, subject, SKOS_PREF_LABEL)
        if not label:
            continue
        rows.append((uri_code(subject), label))
    rows.sort(key=lambda r: r[0].lower())
    write_csv(OUTPUT, ["code", "label"], rows)
    print(f"Wrote {OUTPUT} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
