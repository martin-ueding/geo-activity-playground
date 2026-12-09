import datetime
import io
import logging
import pathlib
import shutil
from collections.abc import Generator
from contextlib import contextmanager
from typing import Any

import matplotlib.pylab as pl
import numpy as np
import sqlalchemy
from flask import Blueprint, Response, redirect, render_template, request, url_for
from flask_babel import gettext as _
from PIL import Image, ImageDraw

from ...core.activity_dimensions import Dimension
from ...core.activity_query import ActivityQuery
from ...core.config import ConfigAccessor
from ...core.datamodel import (
    DB,
    PrivacyZone,
    SmartCollection,
    UiConfig,
    get_time_series,
)
from ...core.grid import geojson_bounding_box_for_tile_collection
from ...core.raster_map import (
    OSM_TILE_SIZE,
    GeoBounds,
    PixelBounds,
    get_sensible_zoom_level,
)
from ...core.stored_queries import find_collection
from ...core.tile_visits import (
    get_activity_ids_in_tile,
    get_tile_medians,
)
from ...core.tiles import compute_tile_float, get_tile_upper_left_lat_lon
from ...webui.authenticator import Authenticator, needs_authentication
from ...webui.flasher import Flasher, FlashTypes
from ...webui.search_context import (
    dimension_from_request,
    query_from_request,
    search_context,
)
from ..explorer.clustering import get_biggest_cluster_members
from .cache import (
    blob_to_counts,
    delete_all_heatmap_cache,
    delete_stale_heatmap_cache,
    get_tile_cache,
    write_tile_cache,
)
from .model import HeatmapTileCache

logger = logging.getLogger(__name__)

TILE_PIXELS = (OSM_TILE_SIZE, OSM_TILE_SIZE)
TOTAL_LAYER = "total"


@contextmanager
def _handle_db_lock(message: str) -> Generator[None, None, None]:
    try:
        yield
    except sqlalchemy.exc.OperationalError:
        logger.warning(message)
        DB.session.rollback()


def make_heatmap_blueprint(
    config_accessor: ConfigAccessor,
    authenticator: Authenticator,
) -> Blueprint:
    blueprint = Blueprint("heatmap", __name__, template_folder="templates")

    @blueprint.route("/")
    def index():
        _query, search_vars = search_context(authenticator, colorable=True)

        zoom = 14
        medians = get_tile_medians(zoom)
        median_lat, median_lon = get_tile_upper_left_lat_lon(
            medians[0], medians[1], zoom
        )
        biggest_cluster_members = get_biggest_cluster_members(zoom)

        context = {
            "center": {
                "latitude": median_lat,
                "longitude": median_lon,
                "bbox": (
                    geojson_bounding_box_for_tile_collection(
                        biggest_cluster_members, zoom
                    )
                    if biggest_cluster_members
                    else "null"
                ),
            },
            **search_vars,
        }

        return render_template("heatmap/index.html.j2", **context)

    @blueprint.route("/tile/<int:z>/<int:x>/<int:y>.png")
    def tile(x: int, y: int, z: int):
        query = query_from_request()
        f = io.BytesIO()
        pl.imsave(
            f,
            _render_tile_image(
                x,
                y,
                z,
                query,
                dimension_from_request(),
                config_accessor.ui(),
            ),
            format="png",
        )
        return Response(
            bytes(f.getbuffer()),
            mimetype="image/png",
            headers={"Cache-Control": "no-cache"},
        )

    @blueprint.route(
        "/download/<float:north>/<float:east>/<float:south>/<float:west>/heatmap.png"
    )
    def download(north: float, east: float, south: float, west: float):
        query = query_from_request()
        dimension = dimension_from_request()
        geo_bounds = GeoBounds(south, west, north, east)
        tile_bounds = get_sensible_zoom_level(geo_bounds, (4000, 4000))
        pixel_bounds = PixelBounds.from_tile_bounds(tile_bounds)

        # RGBA, as produced by `_render_tile_image`.
        background = np.zeros((*pixel_bounds.shape, 4))
        for x in range(tile_bounds.x1, tile_bounds.x2):
            for y in range(tile_bounds.y1, tile_bounds.y2):
                i = y - tile_bounds.y1
                j = x - tile_bounds.x1

                background[
                    i * OSM_TILE_SIZE : (i + 1) * OSM_TILE_SIZE,
                    j * OSM_TILE_SIZE : (j + 1) * OSM_TILE_SIZE,
                    :,
                ] = _render_tile_image(
                    x,
                    y,
                    tile_bounds.zoom,
                    query,
                    dimension,
                    config_accessor.ui(),
                )

        f = io.BytesIO()
        pl.imsave(f, background, format="png")
        return Response(
            bytes(f.getbuffer()),
            mimetype="image/png",
            headers={
                "Content-disposition": 'attachment; filename="heatmap.png"',
                "Cache-Control": "no-cache",
            },
        )

    return blueprint


def register_heatmap_settings(
    blueprint: Blueprint, authenticator: Authenticator, flasher: Flasher
) -> None:
    """Register the heatmap cache maintenance route onto the settings blueprint."""

    @blueprint.route("/heatmap-cache", methods=["GET", "POST"])
    @needs_authentication(authenticator)
    def heatmap_cache():
        if request.method == "POST":
            action = request.form.get("action")
            if action == "reset_heatmap_cache":
                logger.info("User requested reset of heatmap cache.")
                dropped = delete_all_heatmap_cache()
                heatmap_cache_dir = pathlib.Path("Cache/Heatmap")
                if heatmap_cache_dir.exists():
                    shutil.rmtree(heatmap_cache_dir)
                flasher.flash_message(
                    _("Heatmap cache has been cleared (%(dropped)s tiles).")
                    % {"dropped": dropped},
                    FlashTypes.SUCCESS,
                )
            elif action == "cleanup_heatmap_cache_stale":
                logger.info("User requested cleanup of stale heatmap cache.")
                cutoff = datetime.datetime.now() - datetime.timedelta(days=182)
                dropped = delete_stale_heatmap_cache(cutoff)
                flasher.flash_message(
                    _(
                        "Dropped %(dropped)s stale heatmap cache tiles (unused for six months)."
                    )
                    % {"dropped": dropped},
                    FlashTypes.SUCCESS,
                )
            return redirect(url_for(".heatmap_cache"))

        total_tiles, stats = _heatmap_cache_stats()
        return render_template(
            "settings/heatmap-cache.html.j2",
            heatmap_cache_total_tiles=total_tiles,
            heatmap_cache_stats=stats,
        )


def _heatmap_cache_stats() -> tuple[int, list[dict[str, Any]]]:
    grouped_rows = DB.session.execute(
        sqlalchemy.select(
            HeatmapTileCache.collection_id,
            sqlalchemy.func.count(HeatmapTileCache.id).label("num_tiles"),
            sqlalchemy.func.sum(HeatmapTileCache.num_activities).label(
                "num_activities"
            ),
            sqlalchemy.func.max(HeatmapTileCache.last_used).label("last_used"),
        )
        .group_by(HeatmapTileCache.collection_id)
        .order_by(
            HeatmapTileCache.collection_id.is_not(None),
            HeatmapTileCache.collection_id,
        )
    ).all()

    names = {
        collection.id: collection.name
        for collection in DB.session.scalars(sqlalchemy.select(SmartCollection))
    }

    stats: list[dict[str, Any]] = []
    total_tiles = 0
    for row in grouped_rows:
        num_tiles = int(row.num_tiles or 0)
        total_tiles += num_tiles
        stats.append(
            {
                "description": (
                    _("All activities")
                    if row.collection_id is None
                    else names.get(row.collection_id, f"#{row.collection_id}")
                ),
                "num_tiles": num_tiles,
                "num_activities": int(row.num_activities or 0),
                "last_used": row.last_used,
            }
        )
    return total_tiles, stats


def _get_layers(
    x: int,
    y: int,
    z: int,
    query: ActivityQuery,
    matching_activity_ids: frozenset[int] | None,
    dimension: Dimension | None,
    min_activities: int,
) -> dict[str, np.ndarray]:
    """Arrays by name, with the number of activities as ``TOTAL_LAYER``."""
    activity_ids = get_activity_ids_in_tile(z, x, y)
    collection = None
    if matching_activity_ids is not None:
        activity_ids &= matching_activity_ids
        collection = find_collection(query)
    collection_id = collection.id if collection else None
    should_use_cache = matching_activity_ids is None or collection is not None
    cache_key = (z, x, y, collection_id, dimension.key if dimension else None)

    weights = dimension.weights(activity_ids) if dimension else None
    layers = {TOTAL_LAYER: np.zeros(TILE_PIXELS, dtype=np.int32)}
    parsed_activities: set[int] = set()

    if should_use_cache:
        cache_entry = None
        with _handle_db_lock(
            f"Failed to read heatmap cache for {cache_key}, recomputing."
        ):
            cache_entry = get_tile_cache(*cache_key)
        if cache_entry:
            try:
                cached_layers = _unstack(cache_entry)
            except ValueError:
                logger.warning(f"Resetting corrupted heatmap cache for {cache_key}.")
            else:
                cached_ids = set(cache_entry.included_activity_ids or [])
                if cached_ids <= activity_ids and (
                    weights is None
                    or all(
                        cache_entry.weights.get(str(id)) == weights.get(id)
                        for id in cached_ids
                    )
                ):
                    layers = cached_layers
                    parsed_activities = cached_ids
                else:
                    logger.warning(
                        f"Resetting heatmap cache for {cache_key} because activities have been removed or changed."
                    )

    for activity_id in activity_ids - parsed_activities:
        time_series = None
        with _handle_db_lock(
            f"Skipping activity {activity_id} for {x=}/{y=}/{z=} due to DB error."
        ):
            try:
                time_series = get_time_series(activity_id)
            except ValueError:
                logger.warning(
                    f"Skipping deleted activity {activity_id} for {x=}/{y=}/{z=}."
                )
        if time_series is None:
            continue
        parsed_activities.add(activity_id)
        painted = _paint_activity(time_series, x=x, y=y, z=z)
        layers[TOTAL_LAYER] += painted
        for name, weight in (weights[activity_id] if weights else {}).items():
            if name not in layers:
                layers[name] = np.zeros(TILE_PIXELS)
            layers[name] += weight * painted

    if should_use_cache:
        with _handle_db_lock(f"Failed to write heatmap cache for {cache_key}."):
            write_tile_cache(
                zoom=z,
                tile_x=x,
                tile_y=y,
                collection_id=collection_id,
                counts=_stack(layers) if dimension else layers[TOTAL_LAYER],
                included_activity_ids=parsed_activities,
                min_activities=min_activities,
                dimension=dimension.key if dimension else None,
                weights=weights,
            )
    return layers


def _stack(layers: dict[str, np.ndarray]) -> np.ndarray:
    names = sorted(layers.keys() - {TOTAL_LAYER})
    return np.stack([layers[name] for name in [TOTAL_LAYER, *names]])


def _unstack(cache_entry: HeatmapTileCache) -> dict[str, np.ndarray]:
    stack = blob_to_counts(cache_entry.counts).reshape(-1, *TILE_PIXELS)
    total, *others = stack
    names = sorted(set().union(*(cache_entry.weights or {}).values()))
    return {
        TOTAL_LAYER: total.astype(np.int32),
        **dict(zip(names, others, strict=True)),
    }


def _paint_activity(time_series, *, x: int, y: int, z: int) -> np.ndarray:
    painted = np.zeros(TILE_PIXELS, dtype=np.int32)
    for _segment_id, group in time_series.groupby("segment_id"):
        xy_pixels = (
            np.array([group["x"] * 2**z - x, group["y"] * 2**z - y]).T * OSM_TILE_SIZE
        )
        im = Image.new("L", TILE_PIXELS)
        draw = ImageDraw.Draw(im)
        pixels = list(map(int, xy_pixels.flatten()))
        draw.line(pixels, fill=1, width=max(3, 6 * (z - 17)))
        painted += np.array(im)
    return painted


def _privacy_zone_pixel_mask(x: int, y: int, z: int) -> np.ndarray | None:
    """Boolean mask, True where the pixel falls inside a privacy zone.

    Computed from the raw zone polygons rather than baked into the heatmap
    cache, so that the cache doesn't need to be invalidated when zones or
    the privacy toggle change.
    """
    privacy_zones = DB.session.scalars(sqlalchemy.select(PrivacyZone)).all()
    if not privacy_zones:
        return None
    im = Image.new("L", TILE_PIXELS)
    draw = ImageDraw.Draw(im)
    for privacy_zone in privacy_zones:
        lon = [point[0] for point in privacy_zone.points]
        lat = [point[1] for point in privacy_zone.points]
        tile_x, tile_y = compute_tile_float(np.array(lat), np.array(lon), z)
        pixel_coords = list(
            zip((tile_x - x) * OSM_TILE_SIZE, (tile_y - y) * OSM_TILE_SIZE)
        )
        draw.polygon(pixel_coords, fill=1)
    return np.array(im, dtype=bool)


def _render_tile_image(
    x: int,
    y: int,
    z: int,
    query: ActivityQuery,
    dimension: Dimension | None,
    config: UiConfig,
) -> np.ndarray:
    matching_activity_ids = query.activity_ids()
    layers = _get_layers(
        x,
        y,
        z,
        query,
        matching_activity_ids,
        dimension,
        config.heatmap_cache_min_activities,
    )
    tile_counts = layers[TOTAL_LAYER].astype(float)

    if config.apply_privacy_zones_to_heatmap:
        mask = _privacy_zone_pixel_mask(x, y, z)
        if mask is not None:
            tile_counts[mask] = 0

    tile_counts = np.sqrt(tile_counts) / 5
    tile_counts[tile_counts > 1.0] = 1.0

    if dimension:
        # The color is taken, hence the opacity has to stand for the count.
        data_color = np.empty((*TILE_PIXELS, 4))
        data_color[..., :3] = dimension.coloring(matching_activity_ids).rgb(layers)
        data_color[..., 3] = 0.4 + 0.6 * tile_counts
    else:
        cmap = pl.get_cmap(config.color_scheme_for_heatmap)
        data_color = cmap(tile_counts)
        data_color[..., 3] = 0.8
    data_color[tile_counts == 0, 3] = 0.0
    return data_color
