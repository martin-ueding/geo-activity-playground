import pytest
import sqlalchemy as sa
from flask import Flask
from flask.testing import FlaskClient

from geo_activity_playground.core.config import ConfigAccessor
from geo_activity_playground.core.datamodel import DB, SmartCollection
from geo_activity_playground.core.stored_queries import get_recent_queries
from geo_activity_playground.core.tile_visits import get_visited_tiles
from geo_activity_playground.features.heatmap.model import HeatmapTileCache


def collections() -> dict[str, str]:
    return {
        collection.name: str(collection.activity_query)
        for collection in DB.session.scalars(sa.select(SmartCollection))
    }


def flashes(client: FlaskClient) -> list[str]:
    with client.session_transaction() as session:
        return [category for category, _ in session.pop("_flashes", [])]


@pytest.fixture
def rides(seeded_app: Flask, seeded_client: FlaskClient) -> int:
    seeded_client.post(
        "/collections/save?redirect=/search/",
        data={"name": "Rides", "q": "kind:radfahrt"},
    )
    flashes(seeded_client)
    with seeded_app.app_context():
        id = DB.session.scalar(sa.select(SmartCollection.id))
    assert id is not None
    return id


def cache_tile(id: int | None) -> None:
    DB.session.add(
        HeatmapTileCache(
            zoom=14,
            tile_x=1,
            tile_y=2,
            collection_id=id,
            counts=b"",
            included_activity_ids=[],
            num_activities=0,
        )
    )
    DB.session.commit()


def cached_collections() -> list[int | None]:
    return list(DB.session.scalars(sa.select(HeatmapTileCache.collection_id)))


def test_save(seeded_app: Flask, seeded_client: FlaskClient) -> None:
    seeded_client.get("/search/", query_string={"q": "kind:Radfahrt"})
    response = seeded_client.post(
        "/collections/save?redirect=/heatmap/",
        data={"name": " Rides ", "q": "kind:radfahrt"},
    )
    assert response.location == "/heatmap/?q=kind%3ARadfahrt"
    page = seeded_client.get(response.location).text
    assert "★ Rides" in page
    with seeded_app.app_context():
        assert collections() == {"Rides": "kind:Radfahrt"}
        assert get_recent_queries() == []
    assert "kind:Radfahrt" in seeded_client.get("/collections/").text


@pytest.mark.parametrize(
    "name, text",
    [
        ("Rides", "kind:Wanderung"),
        ("Other", "kind:Radfahrt"),
        ("", "kind:Wanderung"),
        ("Other", ""),
        ("Other", "bogus:1"),
    ],
)
def test_save_refused(
    seeded_app: Flask, seeded_client: FlaskClient, rides: int, name: str, text: str
) -> None:
    seeded_client.post(
        "/collections/save?redirect=/search/", data={"name": name, "q": text}
    )
    assert flashes(seeded_client) == ["danger"]
    with seeded_app.app_context():
        assert collections() == {"Rides": "kind:Radfahrt"}


@pytest.mark.parametrize(
    "name, text, cached",
    [("Bike", "kind:Radfahrt", True), ("Rides", "kind:Radfahrt limit:1", False)],
)
def test_edit(
    seeded_app: Flask,
    seeded_client: FlaskClient,
    rides: int,
    name: str,
    text: str,
    cached: bool,
) -> None:
    with seeded_app.app_context():
        cache_tile(rides)
        cache_tile(None)
    page = seeded_client.get(f"/collections/{rides}/edit").text
    assert 'value="Rides"' in page
    assert 'value="kind:Radfahrt"' in page
    response = seeded_client.post(
        f"/collections/{rides}/edit", data={"name": name, "q": text}
    )
    assert response.location == "/collections/"
    with seeded_app.app_context():
        assert collections() == {name: text}
        assert (rides in cached_collections()) == cached
        assert None in cached_collections()


def test_edit_with_mistake(
    seeded_app: Flask, seeded_client: FlaskClient, rides: int
) -> None:
    page = seeded_client.post(
        f"/collections/{rides}/edit", data={"name": "Bike", "q": "kind:Radfart"}
    ).text
    assert 'value="Bike"' in page
    assert 'value="kind:Radfart"' in page
    assert "alert-warning" in page
    with seeded_app.app_context():
        assert collections() == {"Rides": "kind:Radfahrt"}


def test_delete(seeded_app: Flask, seeded_client: FlaskClient, rides: int) -> None:
    with seeded_app.app_context():
        cache_tile(rides)
        cache_tile(None)
    seeded_client.post(f"/collections/{rides}/delete")
    with seeded_app.app_context():
        assert collections() == {}
        assert cached_collections() == [None]


def test_explorer_collection(
    seeded_app: Flask, seeded_client: FlaskClient, rides: int
) -> None:
    def num_tiles() -> int:
        with seeded_app.app_context():
            return len(get_visited_tiles(17))

    def count_in_explorer(id: int | str) -> None:
        seeded_client.post("/settings/explorer-filter", data={"collection": id})

    everything = num_tiles()
    count_in_explorer(rides)
    of_rides = num_tiles()
    assert 0 < of_rides < everything

    seeded_client.post(f"/collections/{rides}/delete")
    with seeded_app.app_context():
        assert collections() == {"Rides": "kind:Radfahrt"}

    seeded_client.post(
        f"/collections/{rides}/edit", data={"name": "Rides", "q": "-kind:Radfahrt"}
    )
    assert 0 < num_tiles() < everything
    assert num_tiles() != of_rides

    count_in_explorer("")
    assert num_tiles() == everything
    with seeded_app.app_context():
        assert ConfigAccessor().ui().explorer_collection is None
