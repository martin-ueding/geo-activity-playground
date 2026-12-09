import urllib.parse

from flask import abort, redirect, request

from ..core.activity_dimensions import DIMENSIONS, DIMENSIONS_BY_KEY, Dimension
from ..core.activity_query import PREDICATES, ActivityQuery
from ..core.stored_queries import (
    find_collection,
    get_collections,
    get_recent_queries,
    register_query,
)
from .authenticator import Authenticator
from .legacy_search import LEGACY_PARAMETERS, query_from_legacy_parameters


def query_from_request() -> ActivityQuery:
    return ActivityQuery.parse(request.args.get("q", ""))


def dimension_from_request() -> Dimension | None:
    return DIMENSIONS_BY_KEY.get(request.args.get("color", ""))


def search_context(
    authenticator: Authenticator, colorable: bool = False
) -> tuple[ActivityQuery, dict]:
    """Parse the query from the request, record it, and build the template variables.

    With `colorable` the page offers to color the map by a dimension.

    Returns the query and the variables that ``query_form.html.j2`` needs; the
    latter are meant to be splatted into ``render_template``.
    """
    _redirect_legacy_parameters()

    query = query_from_request()
    if authenticator.is_authenticated():
        register_query(query)

    text = request.args["q"] if query.errors else str(query)
    dimension = dimension_from_request() if colorable else None
    view = {"color": dimension.key} if dimension else {}
    return query, {
        **query_bar_context(query, text),
        "query_collection": find_collection(query),
        "base_query_str": query_string(text, **view),
        "view": view,
        "dimensions": DIMENSIONS if colorable else [],
        "coloring": dimension.coloring(query.activity_ids()) if dimension else None,
        "smart_collections": [
            (collection.name, str(collection.activity_query))
            for collection in get_collections()
        ],
        "recent_queries": list(map(str, get_recent_queries())),
    }


def query_bar_context(query: ActivityQuery, text: str) -> dict:
    """The variables that ``query_bar.html.j2`` needs."""
    return {
        "query_text": text,
        "query_errors": query.errors,
        "query_predicates": [predicate.describe() for predicate in PREDICATES],
    }


def query_string(text: str, **view: str) -> str:
    return urllib.parse.urlencode(({"q": text} if text else {}) | view)


def _redirect_legacy_parameters() -> None:
    if not LEGACY_PARAMETERS & request.args.keys():
        return
    legacy = query_from_legacy_parameters(request.args)
    parameters = [
        (key, value)
        for key, value in request.args.items(multi=True)
        if key not in LEGACY_PARAMETERS and key != "q"
    ]
    if text := f"{request.args.get('q', '')} {legacy}".strip():
        parameters.append(("q", text))
    abort(
        redirect(
            f"{request.script_root}{request.path}?{urllib.parse.urlencode(parameters)}"
        )
    )
