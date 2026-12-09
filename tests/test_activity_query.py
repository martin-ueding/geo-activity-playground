import pytest
from flask.testing import FlaskClient

from geo_activity_playground.core.activity_query import PREDICATES, PREDICATES_BY_KEY


def test_keys_and_aliases_are_unique() -> None:
    names = [name for p in PREDICATES for name in (p.key, *p.aliases)]
    assert len(names) == len(set(names)) == len(PREDICATES_BY_KEY)


@pytest.mark.parametrize("predicate", PREDICATES, ids=lambda p: p.key)
def test_every_suggester_runs(seeded_client: FlaskClient, predicate) -> None:
    response = seeded_client.get(
        "/search/query/suggest", query_string={"key": predicate.key, "prefix": ""}
    )
    assert response.status_code == 200
    assert isinstance(response.json, list)


def test_kind_suggestions_have_counts(seeded_client: FlaskClient) -> None:
    suggestions = seeded_client.get(
        "/search/query/suggest", query_string={"key": "kind"}
    ).json
    assert suggestions
    assert all(s["count"] is not None for s in suggestions)


def test_date_suggests_months_of_a_year(seeded_client: FlaskClient) -> None:
    years = seeded_client.get(
        "/search/query/suggest", query_string={"key": "date"}
    ).json
    year = next(s["value"] for s in years if s["value"].isdigit())
    months = seeded_client.get(
        "/search/query/suggest", query_string={"key": "date", "prefix": f"{year}-"}
    ).json
    assert months
    assert all(s["value"].startswith(f"{year}-") for s in months)


def test_alias_resolves(seeded_client: FlaskClient) -> None:
    by_key = seeded_client.get(
        "/search/query/suggest", query_string={"key": "equipment"}
    ).json
    by_alias = seeded_client.get(
        "/search/query/suggest", query_string={"key": "eq"}
    ).json
    assert by_key == by_alias


def test_unknown_key_yields_nothing(seeded_client: FlaskClient) -> None:
    response = seeded_client.get(
        "/search/query/suggest", query_string={"key": "nonsense"}
    )
    assert response.json == []
