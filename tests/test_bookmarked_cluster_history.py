import datetime as dt
import io

from PIL import Image

from geo_activity_playground.core.datamodel import DB, Activity, TileVisit
from geo_activity_playground.features.explorer.clustering import (
    compute_current_state_for_zoom,
    get_bookmarked_cluster_size_history_df,
    mark_cluster_history_stale,
    rebuild_cluster_history_if_stale,
)
from geo_activity_playground.features.explorer.model import ExplorerTileBookmark


def _seed_clusters(app):
    """Two small clusters later join, while a larger one stays elsewhere."""

    def cross(x, y):
        return {(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)}

    with app.app_context():
        early = dt.datetime(2025, 12, 29, 10)
        bridge = dt.datetime(2026, 1, 3, 10)
        later = dt.datetime(2026, 1, 5, 10)
        left = cross(100, 200) | cross(101, 200)
        right = cross(104, 200) | cross(105, 200)
        other = set().union(*(cross(x, 300) for x in range(500, 510)))
        new = (cross(102, 200) | cross(103, 200)) - left - right
        seen = set()
        for activity_id, (time, tiles) in enumerate(
            [(early, left | right | other), (bridge, new), (later, {(900, 900)})],
            start=1,
        ):
            DB.session.add(Activity(id=activity_id, name=f"Ride {activity_id}"))
            for x, y in sorted(tiles - seen):
                DB.session.add(
                    TileVisit(
                        zoom=17,
                        tile_x=x,
                        tile_y=y,
                        first_activity_id=activity_id,
                        first_time=time,
                        last_activity_id=activity_id,
                        last_time=time,
                        visit_count=1,
                    )
                )
            seen |= tiles
        # The bookmark itself is on the bridge, first activated in 2026.
        DB.session.add_all(
            [
                ExplorerTileBookmark(
                    id=1, name="Region", zoom=17, tile_x=102, tile_y=200
                ),
                ExplorerTileBookmark(
                    id=2, name="Other region", zoom=17, tile_x=500, tile_y=300
                ),
                ExplorerTileBookmark(
                    id=3, name="Unclustered", zoom=17, tile_x=900, tile_y=900
                ),
            ]
        )
        DB.session.commit()
        compute_current_state_for_zoom(17)
        mark_cluster_history_stale([17])


def test_bookmark_history_follows_largest_predecessor_and_mergers(app):
    _seed_clusters(app)
    with app.app_context():
        assert rebuild_cluster_history_if_stale(17)
        history = get_bookmarked_cluster_size_history_df(17, (102, 200))
        assert list(history.max_cluster_size) == [2, 2, 6, 6]
        assert list(history.time.dt.to_pydatetime()) == [
            dt.datetime(2025, 12, 29, 10),
            dt.datetime(2026, 1, 1),
            dt.datetime(2026, 1, 3, 10),
            dt.datetime(2026, 1, 5, 10),
        ]
        other = get_bookmarked_cluster_size_history_df(17, (500, 300))
        assert list(other.max_cluster_size) == [10, 10, 10]
        assert get_bookmarked_cluster_size_history_df(17, (900, 900)).empty
        assert get_bookmarked_cluster_size_history_df(14, (102, 200)).empty


def test_bookmark_plot_routes_and_ui(client, app):
    _seed_clusters(app)
    response = client.get("/explorer/17/server-side")
    assert response.status_code == 200
    assert b"Bookmarked cluster history" in response.data
    assert b"Cluster size history" in response.data
    assert response.data.count(b"history: true") == 3
    assert b"cluster-history-radio-controls" in response.data
    assert b"cluster-history-checkbox-controls" in response.data
    assert b"/explorer/17/evolution/cluster-comparison.json" in response.data
    comparison = client.get("/explorer/17/evolution/cluster-comparison.json").get_json()
    assert [item["id"] for item in comparison["series"]] == [
        "primary",
        "bookmark_1",
        "bookmark_2",
    ]
    assert [item["label"] for item in comparison["series"]] == [
        "Primary cluster",
        "Region",
        "Other region",
    ]
    comparison_spec = comparison["spec"]
    signal = next(
        s for s in comparison_spec["signals"] if s["name"] == "visibleClusterIds"
    )
    assert signal["value"] == ["primary", "bookmark_1", "bookmark_2"]
    aligned = next(
        d["values"]
        for d in comparison_spec["data"]
        if d.get("values") and "bookmark_1" in d["values"][0]
    )
    assert aligned[-1]["primary"] == 10
    assert aligned[-1]["bookmark_1"] == 6
    assert aligned[-1]["bookmark_2"] == 10

    response = client.get("/explorer/17/evolution/bookmark/1.json")
    assert response.status_code == 200
    spec = response.get_json()["spec"]
    assert spec
    values = next(
        data["values"]
        for data in spec["data"]
        if data.get("values") and "max_cluster_size" in data["values"][0]
    )
    assert [point["max_cluster_size"] for point in values] == [2, 2, 6, 6]
    assert client.get("/explorer/17/evolution/bookmark/3.json").get_json() == {
        "spec": None
    }
    assert client.get("/explorer/17/evolution/bookmark/999.json").status_code == 404
    assert client.get("/explorer/14/evolution/bookmark/1.json").status_code == 404


def test_dated_growth_map_compares_selected_region(client, app):
    _seed_clusters(app)
    metadata = client.get("/explorer/17/cluster-history/metadata.json").get_json()
    assert [row["date"] for row in metadata["dates"]] == [
        "2025-12-29",
        "2026-01-03",
        "2026-01-05",
    ]
    cutoff = metadata["dates"][0]["last_event_index"]
    latest = metadata["latest_event_index"]
    route = "/explorer/17/cluster-history/growth.geojson"
    early = client.get(f"{route}?bookmark_id=1&event_index={cutoff}").get_json()
    assert early["counts"] == {"old": 2, "merged": 2, "new": 2}
    assert early["event_index"] == cutoff
    assert early["latest_event_index"] == latest
    assert len(early["features"]) == 6
    assert {feature["properties"]["delta"] for feature in early["features"]} == {
        "old",
        "merged",
        "new",
    }
    assert client.get(f"{route}?bookmark_id=1&event_index={latest}").get_json()[
        "counts"
    ] == {"old": 6, "merged": 0, "new": 0}
    assert client.get(f"{route}?bookmark_id=1&event_index=0").get_json()["counts"] == {
        "old": 0,
        "merged": 0,
        "new": 6,
    }
    assert client.get(f"{route}?event_index={cutoff}").get_json()["counts"] == {
        "old": 10,
        "merged": 0,
        "new": 0,
    }
    assert client.get(f"{route}?bookmark_id=3").status_code == 404
    assert client.get(f"{route}?bookmark_id=999").status_code == 404
    assert (
        client.get(
            "/explorer/14/cluster-history/growth.geojson?bookmark_id=1"
        ).status_code
        == 404
    )
    page = client.get("/explorer/17/server-side").data
    assert b"Cluster growth to latest visit" in page
    assert b'type="date"' in page


def test_growth_context_renders_only_current_visited_tiles(client, app):
    _seed_clusters(app)
    url = "/explorer/17/tile/17/{x}/{y}.png?color_strategy=history_context"
    # This tile was explored, but belongs to no cluster at all.
    visited = client.get(url.format(x=900, y=900))
    assert visited.status_code == 200
    image = Image.open(io.BytesIO(visited.data)).convert("RGBA")
    r, g, b, alpha = image.getpixel((128, 128))
    assert r == g == b and alpha > 0
    missing = client.get(url.format(x=901, y=900))
    assert missing.status_code == 200
    assert (
        Image.open(io.BytesIO(missing.data)).convert("RGBA").getchannel("A").getbbox()
        is None
    )
    page = client.get("/explorer/17/server-side").data
    assert b'id="cluster-history-explored"' in page
    assert b"Show explored tiles" in page


def test_ranked_cluster_history_merger_and_rank_switch(client, app):
    from geo_activity_playground.features.explorer.clustering import (
        get_ranked_cluster_size_history_df,
    )

    # Start with components A (3 tiles), B (2), and C (1). B overtakes A,
    # then joins A, leaving C as the new second-largest cluster.
    def cross(x, y):
        return {(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)}

    visits = [
        set().union(
            *(cross(x, 200) for x in [100, 101, 102, 106, 107]), cross(150, 200)
        ),
        cross(108, 200) | cross(109, 200),
        cross(103, 200) | cross(104, 200) | cross(105, 200),
    ]
    with app.app_context():
        seen = set()
        for activity_id, tiles in enumerate(visits, 1):
            time = dt.datetime(2026, 1, activity_id, 10)
            DB.session.add(Activity(id=activity_id, name=f"Ride {activity_id}"))
            for x, y in sorted(tiles - seen):
                DB.session.add(
                    TileVisit(
                        zoom=17,
                        tile_x=x,
                        tile_y=y,
                        first_activity_id=activity_id,
                        first_time=time,
                        last_activity_id=activity_id,
                        last_time=time,
                        visit_count=1,
                    )
                )
            seen |= tiles
        DB.session.commit()
        compute_current_state_for_zoom(17)
        mark_cluster_history_stale([17])
        assert rebuild_cluster_history_if_stale(17)
        history = get_ranked_cluster_size_history_df(17)
        assert list(history.primary) == [3, 4, 10]
        assert list(history.secondary) == [2, 3, 1]

    # Chart is available independently of regional bookmarks.
    page = client.get("/explorer/17/server-side")
    assert b"/explorer/17/evolution/cluster-comparison.json" in page.data
    assert b"cluster-history-radio-controls" not in page.data
    comparison = client.get("/explorer/17/evolution/cluster-comparison.json").get_json()
    assert [item["id"] for item in comparison["series"]] == ["primary"]
    spec = client.get("/explorer/17/evolution/ranked-clusters.json").get_json()["spec"]
    assert spec
    assert "Primary cluster" in str(spec)
    assert "Secondary cluster" in str(spec)
