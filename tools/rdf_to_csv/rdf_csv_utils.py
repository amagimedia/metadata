"""Shared helpers for SKOS/RDF → CSV converters under tools/rdf_to_csv/."""

from __future__ import annotations

import csv
import os
from typing import Iterable, Sequence

import rdflib
from rdflib import URIRef

SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
METADATA_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "../.."))
SKOS_DIR = os.path.join(METADATA_ROOT, "skos")
CSV_DIR = os.path.join(METADATA_ROOT, "docs", "csv")

SKOS_PREF_LABEL = URIRef("http://www.w3.org/2004/02/skos/core#prefLabel")
SKOS_ALT_LABEL = URIRef("http://www.w3.org/2004/02/skos/core#altLabel")
SKOS_DEFINITION = URIRef("http://www.w3.org/2004/02/skos/core#definition")

EBUCORE = "http://www.ebu.ch/metadata/ontologies/ebucore/ebucore#"


def ebucore_type(name: str) -> URIRef:
    return URIRef(EBUCORE + name)


def skos_path(filename: str) -> str:
    return os.path.join(SKOS_DIR, filename)


def csv_path(filename: str) -> str:
    return os.path.join(CSV_DIR, filename)


def _dedupe_join(texts: list[str]) -> str:
    seen: set[str] = set()
    unique: list[str] = []
    for t in texts:
        if t not in seen:
            seen.add(t)
            unique.append(t)
    return "; ".join(unique)


def english_literals(values: list, *, strict: bool = False) -> list[str]:
    """Prefer @en literals; optionally fall back to untagged if no English exists."""
    en = [str(v) for v in values if getattr(v, "language", None) == "en"]
    if en or strict:
        return en
    return [str(v) for v in values if getattr(v, "language", None) in (None, "")]


def get_english_text(
    g: rdflib.Graph, subject, predicate, *, strict: bool = False
) -> str:
    values = list(g.objects(subject, predicate))
    texts = [
        t.strip()
        for t in english_literals(values, strict=strict)
        if str(t).strip()
    ]
    return _dedupe_join(texts)


def uri_code(node) -> str:
    """Return code from URI fragment, e.g. #_4.1.2 -> 4.1.2, #_zh-CN -> zh-CN."""
    fragment = str(node).rsplit("#", 1)[-1]
    return fragment[1:] if fragment.startswith("_") else fragment


def dotted_numeric_sort_key(code: str):
    parts = code.split(".")
    try:
        return tuple(int(p) for p in parts)
    except ValueError:
        return (code,)


def load_graph(path: str) -> rdflib.Graph:
    g = rdflib.Graph()
    ext = os.path.splitext(path)[1].lower()
    if ext in (".ttl", ".turtle"):
        g.parse(path, format="turtle")
    elif ext in (".rdf", ".xml", ".owl"):
        g.parse(path, format="xml")
    else:
        g.parse(path)
    return g


def iter_typed_subjects(g: rdflib.Graph, type_uri: URIRef):
    return g.subjects(rdflib.RDF.type, type_uri)


def write_csv(path: str, headers: Sequence[str], rows: Iterable[Sequence]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for row in rows:
            writer.writerow(row)
