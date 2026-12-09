"""Conversion of the URL parameters that preceded the `q` parameter."""

import dateutil.parser
from werkzeug.datastructures import MultiDict

from ..core.activity_query import ActivityQuery, Term

REFERENCES = ["kind", "equipment", "tag"]
PLACES = {"start_place": "start", "end_place": "end", "stop_place": "stop"}
LEGACY_PARAMETERS = {
    *REFERENCES,
    *PLACES,
    "device",
    "tag_exclude",
    "name",
    "name_case_sensitive",
    "start_begin",
    "start_end",
    "distance_km_min",
    "distance_km_max",
}


def query_from_legacy_parameters(args: MultiDict) -> ActivityQuery:
    terms = []
    if name := args.get("name"):
        case_sensitive = args.get("name_case_sensitive") == "true"
        terms.append(Term("name", {"case": name} if case_sensitive else name))
    if dates := _range(args, ge="start_begin", lt="start_end", type=_iso_date):
        terms.append(Term("date", dates))
    for key in REFERENCES:
        if ids := _ids(args, key):
            terms.append(Term(key, ids))
    if ids := _ids(args, "tag_exclude"):
        terms.append(Term("tag", ids, negated=True))
    if devices := sorted(set(args.getlist("device"))):
        terms.append(Term("device", devices))
    if distances := _range(
        args, ge="distance_km_min", le="distance_km_max", type=float
    ):
        terms.append(Term("distance", distances))
    for parameter, key in PLACES.items():
        if ids := _ids(args, parameter):
            terms.append(Term(key, ids))
    return ActivityQuery(tuple(terms))


def _ids(args: MultiDict, parameter: str) -> list[int]:
    return sorted(set(args.getlist(parameter, type=int)))


def _range(args: MultiDict, type, **parameters: str) -> dict:
    return {
        bound: value
        for bound, parameter in parameters.items()
        if (value := args.get(parameter, type=type)) is not None
    }


def _iso_date(text: str) -> str:
    if not text:
        raise ValueError
    return dateutil.parser.parse(text).date().isoformat()
