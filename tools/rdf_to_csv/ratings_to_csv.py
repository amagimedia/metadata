#!/usr/bin/env python3
"""Convert ebu_ParentalGuidanceCodeCS_amgext.ttl to a ratings CSV.

Columns: country, country_code, rating_body, rating_code, rating_label,
alternate_rating_label, criteria_label, definition

For each rating body, rating leaves are listed first (with definition), then
criteria leaves if any. Country names come from the English prefLabel in
ebu_Iso3166_CountryCodeCS_amgext.rdf, keyed by the CC prefix of the body label.
English skos:altLabel values (if any) populate alternate_rating_label.
"""

from __future__ import annotations

import csv
import os
import re
from dataclasses import dataclass

import rdflib
from rdflib import URIRef

SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
METADATA_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "../.."))
RATINGS_TTL = os.path.join(METADATA_ROOT, "skos", "ebu_ParentalGuidanceCodeCS_amgext.ttl")
COUNTRY_RDF = os.path.join(METADATA_ROOT, "skos", "ebu_Iso3166_CountryCodeCS_amgext.rdf")
OUTPUT_CSV = os.path.join(METADATA_ROOT, "docs", "csv", "ratings.csv")

TARGET_AUDIENCE = URIRef(
    "http://www.ebu.ch/metadata/ontologies/ebucore/ebucore#TargetAudience"
)
SKOS_PREF_LABEL = URIRef("http://www.w3.org/2004/02/skos/core#prefLabel")
SKOS_ALT_LABEL = URIRef("http://www.w3.org/2004/02/skos/core#altLabel")
SKOS_DEFINITION = URIRef("http://www.w3.org/2004/02/skos/core#definition")
SKOS_BROADER = URIRef("http://www.w3.org/2004/02/skos/core#broader")
COUNTRY_SCHEME_PREFIX = (
    "http://www.ebu.ch/metadata/ontologies/skos/ebu_Iso3166_CountryCodeCS#_"
)

CC_PREFIX_RE = re.compile(r"^([A-Z]{2})-")
STRUCTURAL_LABELS = frozenset({"Rating", "Criteria"})
# Bodies to skip entirely (default fallback _0; unused/placeholder _67)
SKIPPED_BODY_URI_SUFFIXES = frozenset({"#_0", "#_67"})


@dataclass
class Leaf:
    code: str
    label: str
    alt_label: str
    definition: str


@dataclass
class RatingBody:
    country: str
    country_code: str
    rating_body: str
    ratings: list[Leaf]
    criteria: list[Leaf]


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


def get_english_text(g: rdflib.Graph, subject, predicate, *, strict: bool = False) -> str:
    values = list(g.objects(subject, predicate))
    texts = [t.strip() for t in english_literals(values, strict=strict) if str(t).strip()]
    return _dedupe_join(texts)


def build_country_map(g: rdflib.Graph) -> dict[str, str]:
    country_map: dict[str, str] = {}
    for subject in g.subjects(predicate=rdflib.RDF.type):
        uri = str(subject)
        if not uri.startswith(COUNTRY_SCHEME_PREFIX):
            continue
        code = uri[len(COUNTRY_SCHEME_PREFIX) :]
        if not code:
            continue
        label = get_english_text(g, subject, SKOS_PREF_LABEL)
        if label:
            country_map[code] = label
    return country_map


def country_code_from_body(rating_body: str) -> str:
    match = CC_PREFIX_RE.match(rating_body)
    return match.group(1) if match else ""


def get_child_by_label(g: rdflib.Graph, parent, label: str):
    for child in g.subjects(SKOS_BROADER, parent):
        if (child, rdflib.RDF.type, TARGET_AUDIENCE) not in g:
            continue
        if get_english_text(g, child, SKOS_PREF_LABEL) == label:
            return child
    return None


def get_rating_parent(g: rdflib.Graph, body):
    rating_node = get_child_by_label(g, body, "Rating")
    return rating_node if rating_node is not None else body


def get_criteria_parent(g: rdflib.Graph, body):
    return get_child_by_label(g, body, "Criteria")


def get_ordered_children(g: rdflib.Graph, parent) -> list:
    """Return children sorted by dotted numeric URI suffix when possible."""
    children = [
        child
        for child in g.subjects(SKOS_BROADER, parent)
        if (child, rdflib.RDF.type, TARGET_AUDIENCE) in g
    ]

    def sort_key(node):
        fragment = str(node).rsplit("#", 1)[-1]
        # e.g. _4.1.2 -> (4, 1, 2)
        parts = fragment.lstrip("_").split(".")
        try:
            return tuple(int(p) for p in parts)
        except ValueError:
            return (fragment,)

    return sorted(children, key=sort_key)


def uri_code(node) -> str:
    """Return dotted numeric code from URI fragment, e.g. #_4.1.2 -> 4.1.2."""
    fragment = str(node).rsplit("#", 1)[-1]
    return fragment[1:] if fragment.startswith("_") else fragment


def get_leaves_ordered(g: rdflib.Graph, parent) -> list[Leaf]:
    leaves: list[Leaf] = []
    for child in get_ordered_children(g, parent):
        label = get_english_text(g, child, SKOS_PREF_LABEL)
        if not label or label in STRUCTURAL_LABELS:
            continue
        alt_label = get_english_text(g, child, SKOS_ALT_LABEL, strict=True)
        definition = get_english_text(g, child, SKOS_DEFINITION)
        leaves.append(
            Leaf(
                code=uri_code(child),
                label=label,
                alt_label=alt_label,
                definition=definition,
            )
        )
    return leaves


def get_all_rating_bodies(g: rdflib.Graph, country_map: dict[str, str]) -> list[RatingBody]:
    qres = g.query(
        """
        SELECT ?id ?label
        WHERE {
            ?id a <http://www.ebu.ch/metadata/ontologies/ebucore/ebucore#TargetAudience> .
            ?id skos:prefLabel ?label .
            ?id skos:scopeNote ?country .
            FILTER (regex(str(?country), "^Region") && langMatches(lang(?label), "en"))
        }
        """
    )

    bodies: list[RatingBody] = []
    for row in qres:
        # Skip default/placeholder bodies (_0, _67 and their children)
        if any(str(row.id).endswith(suffix) for suffix in SKIPPED_BODY_URI_SUFFIXES):
            continue

        rating_body = str(row.label)
        code = country_code_from_body(rating_body)
        country = country_map.get(code, "") if code else ""

        rating_parent = get_rating_parent(g, row.id)
        criteria_parent = get_criteria_parent(g, row.id)

        # Structural Rating/Criteria nodes are skipped inside get_leaves_ordered.
        ratings = get_leaves_ordered(g, rating_parent)
        criteria = (
            get_leaves_ordered(g, criteria_parent)
            if criteria_parent is not None
            else []
        )

        bodies.append(
            RatingBody(
                country=country,
                country_code=code,
                rating_body=rating_body,
                ratings=ratings,
                criteria=criteria,
            )
        )

    bodies.sort(key=lambda b: (b.country_code, b.rating_body))
    return bodies


def write_csv(bodies: list[RatingBody], path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "country",
                "country_code",
                "rating_body",
                "rating_code",
                "rating_label",
                "alternate_rating_label",
                "criteria_label",
                "definition",
            ]
        )
        for body in bodies:
            for rating in body.ratings:
                writer.writerow(
                    [
                        body.country,
                        body.country_code,
                        body.rating_body,
                        rating.code,
                        rating.label,
                        rating.alt_label,
                        "",
                        rating.definition,
                    ]
                )
            for criteria in body.criteria:
                writer.writerow(
                    [
                        body.country,
                        body.country_code,
                        body.rating_body,
                        criteria.code,
                        "",
                        criteria.alt_label,
                        criteria.label,
                        criteria.definition,
                    ]
                )


def main() -> None:
    country_g = rdflib.Graph()
    country_g.parse(COUNTRY_RDF, format="xml")
    country_map = build_country_map(country_g)

    ratings_g = rdflib.Graph()
    ratings_g.parse(RATINGS_TTL, format="turtle")

    bodies = get_all_rating_bodies(ratings_g, country_map)
    write_csv(bodies, OUTPUT_CSV)
    print(f"Wrote {OUTPUT_CSV} ({sum(len(b.ratings) + len(b.criteria) for b in bodies)} rows, {len(bodies)} bodies)")


if __name__ == "__main__":
    main()
