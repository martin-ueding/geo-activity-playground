import datetime
import io

import numpy as np
import pytest
import sqlalchemy as sa
from flask import Flask
from flask.testing import FlaskClient
from matplotlib.colors import to_rgb
from PIL import Image

from geo_activity_playground.core.activity_dimensions import (
    DIMENSIONS,
    DIMENSIONS_BY_KEY,
    OTHER_COLOR,
    PALETTE,
    CategoricalDimension,
    Dimension,
    activity_color,
)
from geo_activity_playground.core.activity_query import ActivityQuery
from geo_activity_playground.core.datamodel import (
    DB,
    Activity,
    ActivityTile,
    Kind,
    SmartCollection,
)
from geo_activity_playground.features.heatmap.blueprint import TOTAL_LAYER, _get_layers
from geo_activity_playground.features.heatmap.model import HeatmapTileCache

ZOOM = 14
keys = pytest.mark.parametrize("key", list(DIMENSIONS_BY_KEY))


@pytest.fixture
def tile(seeded_app: Flask) -> tuple[int, int]:
    """The tile with the most activities."""
    with seeded_app.app_context():
        x, y = DB.session.execute(
            sa.select(ActivityTile.tile_x, ActivityTile.tile_y)
            .where(ActivityTile.zoom == ZOOM)
            .group_by(ActivityTile.tile_x, ActivityTile.tile_y)
            .order_by(sa.func.count().desc())
            .limit(1)
        ).one()
    return x, y


def layers(
    tile: tuple[int, int], dimension: Dimension | None, text: str = ""
) -> dict[str, np.ndarray]:
    query = ActivityQuery.parse(text)
    return _get_layers(*tile, ZOOM, query, query.activity_ids(), dimension, 0)


def assert_layers_equal(
    actual: dict[str, np.ndarray], expected: dict[str, np.ndarray]
) -> None:
    assert actual.keys() == expected.keys()
    for name in expected:
        np.testing.assert_allclose(actual[name], expected[name], err_msg=name)


def image(client: FlaskClient, tile: tuple[int, int], query: str) -> np.ndarray:
    response = client.get(f"/heatmap/tile/{ZOOM}/{tile[0]}/{tile[1]}.png?{query}")
    assert response.status_code == 200
    return np.array(Image.open(io.BytesIO(response.data)))


@keys
@pytest.mark.parametrize("text", ["", "kind:Radfahrt"])
def test_colored_heatmap_has_the_same_counts(
    seeded_app: Flask, tile: tuple[int, int], key: str, text: str
) -> None:
    with seeded_app.app_context():
        plain = layers(tile, None, text)[TOTAL_LAYER]
        colored = layers(tile, DIMENSIONS_BY_KEY[key], text)
        assert plain.max() > 0
        np.testing.assert_array_equal(colored[TOTAL_LAYER], plain)
        if key in {"kind", "equipment", "device", "year", "season", "weekday"}:
            categories = sum(v for k, v in colored.items() if k.startswith("="))
            np.testing.assert_allclose(categories, plain)


@keys
def test_cached_layers_equal_computed_ones(
    seeded_app: Flask, tile: tuple[int, int], key: str
) -> None:
    with seeded_app.app_context():
        dimension = DIMENSIONS_BY_KEY[key]
        computed = layers(tile, dimension)
        assert DB.session.scalar(
            sa.select(HeatmapTileCache.id).where(HeatmapTileCache.dimension == key)
        )
        assert_layers_equal(layers(tile, dimension), computed)


def test_cache_follows_changed_categories(
    seeded_app: Flask, tile: tuple[int, int]
) -> None:
    with seeded_app.app_context():
        kind = DIMENSIONS_BY_KEY["kind"]
        before = layers(tile, kind)
        activity_id = DB.session.scalar(
            sa.select(ActivityTile.activity_id).where(
                ActivityTile.zoom == ZOOM,
                ActivityTile.tile_x == tile[0],
                ActivityTile.tile_y == tile[1],
            )
        )
        DB.session.get_one(Activity, activity_id).kind = Kind(name="Unicycle")
        DB.session.commit()
        after = layers(tile, kind)
        assert "=Unicycle" not in before
        assert after["=Unicycle"].max() > 0
        np.testing.assert_array_equal(after[TOTAL_LAYER], before[TOTAL_LAYER])


def test_cache_of_collection_is_extended(
    seeded_app: Flask, tile: tuple[int, int]
) -> None:
    with seeded_app.app_context():
        query = ActivityQuery.parse("kind:Radfahrt")
        DB.session.add(SmartCollection(name="Rides", query_json=query.to_json()))
        DB.session.commit()
        kind = DIMENSIONS_BY_KEY["kind"]
        layers(tile, kind, str(query))

        ride = DB.session.scalars(sa.select(Kind).where(Kind.name == "Radfahrt")).one()
        for activity in DB.session.scalars(sa.select(Activity)):
            activity.kind = ride
        DB.session.commit()
        extended = layers(tile, kind, str(query))
        np.testing.assert_array_equal(
            extended[TOTAL_LAYER], layers(tile, None)[TOTAL_LAYER]
        )
        np.testing.assert_allclose(extended["=Radfahrt"], extended[TOTAL_LAYER])


@keys
def test_pages_with_color(
    seeded_app: Flask, seeded_client: FlaskClient, tile: tuple[int, int], key: str
) -> None:
    for text in ["", "kind:Radfahrt", "name:nothing"]:
        for path in ["/heatmap/", "/search/map"]:
            response = seeded_client.get(
                path, query_string={"q": text, "color": key}, follow_redirects=True
            )
            assert response.status_code == 200
            assert f'<option value="{key}" selected>' in response.text
    assert image(seeded_client, tile, f"color={key}")[..., 3].max() > 0

    tracks = seeded_client.get(f"/search/map/aggregate.geojson?color={key}").json
    assert all(f["properties"]["color"].startswith("#") for f in tracks["features"])


def test_unknown_color_is_ignored(
    seeded_client: FlaskClient, tile: tuple[int, int]
) -> None:
    np.testing.assert_array_equal(
        image(seeded_client, tile, "color=bogus"), image(seeded_client, tile, "")
    )
    assert "color-legend" not in seeded_client.get("/heatmap/?color=bogus").text


def test_pixels_have_the_color_of_the_legend(
    seeded_app: Flask, seeded_client: FlaskClient, tile: tuple[int, int]
) -> None:
    with seeded_app.app_context():
        kind = DIMENSIONS_BY_KEY["kind"]
        query = ActivityQuery.parse("kind:Radfahrt")
        (category,) = kind.coloring(query.activity_ids()).categories
    pixels = image(seeded_client, tile, "q=kind:Radfahrt&color=kind")
    painted = pixels[pixels[..., 3] > 0]
    assert len(painted)
    np.testing.assert_allclose(
        painted[:, :3] / 255,
        np.full((len(painted), 3), to_rgb(category.color)),
        atol=0.01,
    )


@keys
def test_legend_terms_select_the_counted_activities(
    seeded_app: Flask, key: str
) -> None:
    with seeded_app.test_request_context():
        dimension = DIMENSIONS_BY_KEY[key]
        if not isinstance(dimension, CategoricalDimension):
            pytest.skip("has no categories")
        for category in dimension.coloring(None).categories:
            if category.term:
                query = ActivityQuery.parse(category.term)
                assert not query.errors
                assert len(query.activity_ids()) == category.count


def test_legend_links_narrow_the_filter_down(seeded_client: FlaskClient) -> None:
    page = seeded_client.get("/heatmap/?q=sort:distance&color=kind").text
    assert "q=sort%3Adistance+kind%3ASpaziergang" in page or (
        "q=sort%3Adistance%20kind%3ASpaziergang" in page
    )


def values(names: str) -> CategoricalDimension:
    return CategoricalDimension("test", "Test", lambda: enumerate(names))


def test_colors_do_not_depend_on_the_filter() -> None:
    dimension = values("aaabbc")
    everything = dimension.coloring(frozenset(range(6)))
    only_b_and_c = dimension.coloring(frozenset({3, 5}))
    assert [c.label for c in everything.categories] == ["a", "b", "c"]
    assert only_b_and_c.colors["=b"] == everything.colors["=b"]
    assert only_b_and_c.colors["=c"] == everything.colors["=c"]


def test_rare_values_share_a_color(app: Flask) -> None:
    names = "".join(letter * (12 - i) for i, letter in enumerate("abcdefghij"))
    dimension = values(names)
    with app.test_request_context():
        coloring = dimension.coloring(frozenset(range(len(names))))
    *shown, other = coloring.categories
    assert [c.label for c in shown] == list("abcdefgh")
    assert len({c.color for c in shown}) == len(PALETTE)
    assert (other.color, other.count) == (OTHER_COLOR, 4 + 3)
    assert sum(c.count for c in coloring.categories) == len(names)
    assert activity_color(coloring, {"=j": 1.0}) == OTHER_COLOR


def test_mean_color_of_mixed_pixels() -> None:
    coloring = values("ab").coloring(frozenset({0, 1}))
    mixed = coloring.rgb(
        {"total": np.array([4]), "=a": np.array([3]), "=b": np.array([1])}
    )
    expected = 0.75 * np.array(to_rgb(coloring.colors["=a"])) + 0.25 * np.array(
        to_rgb(coloring.colors["=b"])
    )
    np.testing.assert_allclose(mixed, [expected])


def test_time_of_day_is_averaged_across_midnight(app: Flask) -> None:
    with app.app_context():
        for hour in (23, 1, 0):
            DB.session.add(
                Activity(name="Ride", start=datetime.datetime(2026, 1, 1, hour))
            )
        DB.session.commit()
        hour = DIMENSIONS_BY_KEY["hour"]
        coloring = hour.coloring(None)
        late, early, midnight = hour.weights([1, 2, 3]).values()
        both = {name: late[name] + early[name] for name in late}
        assert activity_color(coloring, both) == activity_color(coloring, midnight)


def test_keys_are_unique() -> None:
    assert len(DIMENSIONS) == len(DIMENSIONS_BY_KEY)
