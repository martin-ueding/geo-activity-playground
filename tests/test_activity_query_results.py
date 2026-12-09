import datetime
import json
from collections.abc import Iterator

import pytest
import sqlalchemy as sa
from flask import Flask
from flask.testing import FlaskClient
from werkzeug.datastructures import MultiDict

from geo_activity_playground.core.activity_query import ActivityQuery
from geo_activity_playground.core.datamodel import (
    DB,
    Activity,
    ActivityTile,
    Equipment,
    Kind,
    Tag,
)
from geo_activity_playground.core.query_fields import tiles_in_circle
from geo_activity_playground.core.stored_queries import get_recent_queries
from geo_activity_playground.features.places.model import Place, Stay, StayKind
from geo_activity_playground.webui.legacy_search import query_from_legacy_parameters


@pytest.fixture
def activities(app: Flask) -> Iterator[None]:
    # Error messages need a request to know their language.
    with app.test_request_context():
        _add_activities()
        yield


def _add_activities() -> None:
    ride = Kind(name="Ride")
    hike = Kind(name="Hike")
    old_bike = Equipment(name="Old Bike")
    unknown_kind = Kind(name="Unknown")
    unknown_equipment = Equipment(name="Unknown")
    commute = Tag(tag="commute", color="#000000")
    home = Place(name="Home, sweet", latitude=50.0, longitude=7.0)
    DB.session.add_all([ride, hike, old_bike, commute, home])
    DB.session.add_all(
        [
            Activity(
                id=1,
                name="Morning Ride",
                kind=ride,
                equipment=old_bike,
                distance_km=20.0,
                start=datetime.datetime(2024, 1, 31, 23, 59),
                device_from_file="Edge 540",
                tags=[commute],
                stays=[
                    Stay(
                        sequence=0,
                        kind=StayKind.START,
                        place=home,
                        latitude=50.0,
                        longitude=7.0,
                    )
                ],
            ),
            Activity(
                id=2,
                name="evening ride 100%",
                kind=ride,
                equipment=unknown_equipment,
                distance_km=50.0,
                start=datetime.datetime(2024, 2, 1),
                device_from_file="OpenTracks",
            ),
            Activity(
                id=3,
                name="Hike",
                kind=hike,
                equipment=unknown_equipment,
                distance_km=10.0,
                start=datetime.datetime(2025, 6, 1),
            ),
            Activity(id=4, kind=unknown_kind, equipment=unknown_equipment),
        ]
    )
    zoom, ((x, y, _y_max), *_rest) = tiles_in_circle(50.0, 7.0, 1.0)
    DB.session.add_all(
        [
            ActivityTile(activity_id=1, zoom=14, tile_x=100, tile_y=200),
            ActivityTile(activity_id=2, zoom=14, tile_x=102, tile_y=200),
            ActivityTile(activity_id=3, zoom=zoom, tile_x=x, tile_y=y),
        ]
    )
    DB.session.commit()


RESULTS = [
    ("kind:Ride", {1, 2}),
    ("kind:ride", {1, 2}),
    ("kind:Ride,Hike", {1, 2, 3}),
    ("-kind:Ride", {3, 4}),
    ('equipment:"Old Bike"', {1}),
    ('eq:"old bike"', {1}),
    ('-equipment:"Old Bike"', {2, 3, 4}),
    ("tag:commute", {1}),
    ("-tag:commute", {2, 3, 4}),
    ('device:"Edge 540",OpenTracks', {1, 2}),
    ("-device:OpenTracks", {1, 3, 4}),
    ("name:RIDE", {1, 2}),
    ("ride", {1, 2}),
    ("name:=Ride", {1}),
    ("name:%", {2}),
    ("-name:ride", {3, 4}),
    ("name:ride name:100", {2}),
    ("date:2024", {1, 2}),
    ("date:2024-01", {1}),
    ("date:2024-01-31", {1}),
    ("date:>2024", {3}),
    ("date:>=2024-02", {2, 3}),
    ("date:<2024-02", {1}),
    ("date:<=2024-02-01", {1, 2}),
    ("date:2024-02..2025", {2, 3}),
    ("date:2024-02..", {2, 3}),
    ("-date:2024", {3, 4}),
    ("distance:>20", {2}),
    ("distance:>=20km", {1, 2}),
    ("distance:<20", {3}),
    ("distance:10..20", {1, 3}),
    ("distance:..20", {1, 3}),
    ('start:"Home, sweet"', {1}),
    ('end:"Home, sweet"', set()),
    ('stop:"Home, sweet"', {1}),
    ("tile:14/100/200", {1}),
    ("tile:14/101/200~1", {1, 2}),
    ("tile:14/100/200,14/102/200", {1, 2}),
    ("-tile:14/100/200", {2, 3, 4}),
    ("near:50,7~1m", {3}),
    ("similar:2", {2}),
    ("kind:Ride -tag:commute", {2}),
    ("limit:2", {2, 3}),
    ("sort:distance limit:2", {1, 3}),
    ("kind:Ride sort:-distance limit:1", {2}),
    ("kind:Nonsense", set()),
    ("kind:#999", set()),
    ("-kind:#999", {1, 2, 3, 4}),
]


@pytest.mark.parametrize(("text", "expected"), RESULTS, ids=[r[0] for r in RESULTS])
def test_matching_activities(activities, text: str, expected: set[int]) -> None:
    assert ActivityQuery.parse(text).activity_ids() == expected


@pytest.mark.parametrize(
    "text", [text for text, _ in RESULTS if "Nonsense" not in text]
)
def test_round_trip(activities, text: str) -> None:
    query = ActivityQuery.parse(text)
    assert not query.errors
    assert ActivityQuery.parse(str(query)) == query
    assert ActivityQuery.from_json(query.to_json()).to_json() == query.to_json()


@pytest.mark.parametrize("text", ["", "   ", "-", "kind:", "-kind:", '""'])
def test_empty_query_matches_everything(activities, text: str) -> None:
    query = ActivityQuery.parse(text)
    assert not query
    assert query.activity_ids() is None
    assert len(query.activities()) == 4


@pytest.mark.parametrize(
    "text",
    [
        "nonsense:1",
        "kind:Nonsense",
        "date:yesterday",
        "date:2024-13",
        "date:2024-02-30",
        "date:..",
        "distance:far",
        "distance:20",
        "tile:14/100",
        "tile:99/1/1",
        "near:50",
        "near:95,7",
        "similar:abc",
        "sort:color",
        "-sort:date",
        "limit:0",
        "limit:-1",
        "limit:1 limit:2",
    ],
)
def test_mistakes_are_reported_and_match_nothing(activities, text: str) -> None:
    query = ActivityQuery.parse(text)
    assert len(query.errors) == 1
    assert query.activity_ids() == frozenset()


def test_misspelled_name_yields_suggestion(activities) -> None:
    (error,) = ActivityQuery.parse("equipment:OldBike").errors
    assert "“Old Bike”" in error


def test_notation_does_not_change_the_stored_form(activities) -> None:
    a = ActivityQuery.parse("kind:Hike,Ride -tag:commute date:2024")
    b = ActivityQuery.parse("date:2024-01..2024-12 -tag:Commute kind:ride,hike")
    assert a.to_json() == b.to_json()


def test_stored_query_survives_rename(activities) -> None:
    stored = ActivityQuery.parse('equipment:"Old Bike"').to_json()
    old_bike = DB.session.scalars(
        sa.select(Equipment).where(Equipment.name == "Old Bike")
    ).one()
    old_bike.name = "New Bike"
    query = ActivityQuery.from_json(stored)
    assert query.activity_ids() == {1}
    assert str(query) == 'equipment:"New Bike"'


def test_ambiguous_name_stands_for_all_of_them(activities) -> None:
    duplicate = Place(name="Home, sweet", latitude=51.0, longitude=7.0)
    DB.session.add(duplicate)
    DB.session.flush()
    query = ActivityQuery.parse('start:"Home, sweet"')
    assert len(query.terms[0].value) == 2
    assert str(query) == 'start:"Home, sweet"'
    single = ActivityQuery.parse(f"start:#{duplicate.id}")
    assert str(single) == f"start:#{duplicate.id}"


def test_sort_order(activities) -> None:
    def ids(text: str) -> list[int]:
        return ActivityQuery.parse(text).sorted_activities()["id"].tolist()

    assert ids("sort:distance") == [3, 1, 2, 4]
    assert ids("sort:-distance") == [2, 1, 3, 4]
    assert ids("") == [3, 2, 1, 4]


def test_legacy_parameters(activities) -> None:
    query = query_from_legacy_parameters(
        MultiDict(
            [
                ("kind", "1"),
                ("kind", "2"),
                ("tag_exclude", "1"),
                ("name", "Ride"),
                ("name_case_sensitive", "true"),
                ("start_begin", "2024-01-01"),
                ("start_end", ""),
                ("distance_km_min", "5"),
                ("distance_km_max", ""),
                ("start_place", "1"),
            ]
        )
    )
    assert str(query) == (
        "name:=Ride date:2024.. kind:Hike,Ride -tag:commute "
        'distance:>=5 start:"Home, sweet"'
    )


def test_legacy_parameters_are_redirected(
    seeded_app: Flask, seeded_client: FlaskClient
) -> None:
    with seeded_app.app_context():
        kind = DB.session.scalars(sa.select(Kind)).first()
        assert kind
        id, name = kind.id, kind.name
    response = seeded_client.get(f"/search/map?kind={id}&name=&page=2")
    assert response.status_code == 302
    assert response.location == f"/search/map?page=2&q=kind%3A{name}"


PAGES = [
    "/search/",
    "/search/map",
    "/search/map/aggregate.geojson",
    "/heatmap/",
    "/heatmap/tile/14/8378/5477.png",
    "/explorer/14/server-side",
    "/explorer/14/tile/14/8378/5477.png",
    "/summary/",
    "/hall-of-fame/",
    "/eddington/",
    "/eddington/elevation_gain",
    "/places/",
]


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize(
    "text", ["kind:Radfahrt", "kind:Radfahrt limit:1", "name:nothing", "bogus:1"]
)
def test_pages_accept_query(seeded_client: FlaskClient, page: str, text: str) -> None:
    response = seeded_client.get(page, query_string={"q": text})
    assert response.status_code == 200
    if response.mimetype == "text/html":
        assert f'value="{text}"' in response.text
        assert ("alert-warning" in response.text) == (text == "bogus:1")


def test_history(seeded_app: Flask, seeded_client: FlaskClient) -> None:
    for text in ["bogus:1", "kind:Radfahrt", "kind:radfahrt"]:
        seeded_client.get("/search/", query_string={"q": text})
    with seeded_app.app_context():
        assert [str(query) for query in get_recent_queries()] == ["kind:Radfahrt"]


def test_stored_json_is_stable(activities) -> None:
    """Rows in the database and the migration depend on this exact form."""
    query = ActivityQuery.parse("-tag:commute kind:Ride distance:>5 sort:-date limit:3")
    assert json.loads(query.to_json()) == {
        "v": 1,
        "and": [{"kind": [1]}, {"not": {"tag": [1]}}, {"distance": {"gt": 5.0}}],
        "sort": "-date",
        "limit": 3,
    }
