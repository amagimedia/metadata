#!/usr/bin/env python3
"""Regenerate all catalog CSVs under docs/csv/."""

from __future__ import annotations

import runpy
import sys
from pathlib import Path

SCRIPTS = [
    "asset_types_to_csv.py",
    "identifier_types_to_csv.py",
    "segment_types_to_csv.py",
    "genres_to_csv.py",
    "language_codes_to_csv.py",
    "country_codes_to_csv.py",
    "roles_to_csv.py",
    "ratings_to_csv.py",
]


def main() -> int:
    here = Path(__file__).resolve().parent
    for name in SCRIPTS:
        script = here / name
        print(f"Running {name}")
        runpy.run_path(str(script), run_name="__main__")
    return 0


if __name__ == "__main__":
    sys.exit(main())
