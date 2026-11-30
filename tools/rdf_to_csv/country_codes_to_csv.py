#!/usr/bin/env python3
"""Convert ebu_Iso3166_CountryCodeCS_amgext.rdf to docs/csv/country_codes.csv."""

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

SOURCE = skos_path("ebu_Iso3166_CountryCodeCS_amgext.rdf")
OUTPUT = csv_path("country_codes.csv")
TYPE = ebucore_type("CountryCode")


def main() -> None:
    g = load_graph(SOURCE)
    rows = []
    for subject in iter_typed_subjects(g, TYPE):
        label = get_english_text(g, subject, SKOS_PREF_LABEL)
        if not label:
            continue
        rows.append((uri_code(subject), label))
    rows.sort(key=lambda r: r[0])
    write_csv(OUTPUT, ["code", "label"], rows)
    print(f"Wrote {OUTPUT} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
