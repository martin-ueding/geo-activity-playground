import dataclasses
import datetime
import math

import geojson
import sqlalchemy
from flask import Blueprint, Response, jsonify, render_template, request
from flask.typing import ResponseReturnValue
from matplotlib import colormaps
from matplotlib.colors import to_hex

from ...core.activities import make_track_feature
from ...core.activity_dimensions import activity_color
from ...core.activity_query import suggest_values
from ...core.config import ConfigAccessor
from ...core.datamodel import (
    DB,
    Activity,
    apply_privacy_zones_to_tracks_if_enabled,
)
from ..authenticator import Authenticator
from ..search_context import dimension_from_request, query_from_request, search_context


def make_search_blueprint(
    authenticator: Authenticator, config_accessor: ConfigAccessor
) -> Blueprint:
    blueprint = Blueprint("search", __name__, template_folder="templates")
    aggregate_map_activity_cap = 100

    @blueprint.route("/")
    def index():
        query, search_vars = search_context(authenticator)

        activities = query.sorted_activities()
        total = len(activities)
        elapsed_seconds = (
            activities["elapsed_time"].dt.total_seconds().fillna(0).sum()
            if total
            else 0
        )
        total_elapsed_time = datetime.timedelta(seconds=float(elapsed_seconds))
        total_distance_km = (
            float(activities["distance_km"].fillna(0).sum()) if total else 0.0
        )
        total_elevation_gain_m = (
            float(activities["elevation_gain"].fillna(0).sum()) if total else 0.0
        )

        return render_template(
            "search/index.html.j2",
            activities=activities.iterrows(),
            total=total,
            total_elapsed_time=total_elapsed_time,
            total_distance_km=total_distance_km,
            total_elevation_gain_m=total_elevation_gain_m,
            **search_vars,
        )

    @blueprint.route("/map")
    def map_view():
        query, search_vars = search_context(authenticator, colorable=True)
        per_page = config_accessor.ui().search_map_tiles_per_page
        page = max(1, int(request.args.get("page", 1)))

        activities = query.sorted_activities()
        total = len(activities)
        total_pages = math.ceil(total / per_page) if total else 1
        page = min(page, total_pages) if total_pages else 1
        slice_start = (page - 1) * per_page
        page_df = activities.iloc[slice_start : slice_start + per_page]
        activities_page = list(page_df.iterrows())

        pagination_first = (page - 1) * per_page + 1 if total else 0
        pagination_last = min(page * per_page, total)
        elapsed_seconds = (
            activities["elapsed_time"].dt.total_seconds().fillna(0).sum()
            if total
            else 0
        )
        total_elapsed_time = datetime.timedelta(seconds=float(elapsed_seconds))
        total_distance_km = (
            float(activities["distance_km"].fillna(0).sum()) if total else 0.0
        )
        total_elevation_gain_m = (
            float(activities["elevation_gain"].fillna(0).sum()) if total else 0.0
        )

        return render_template(
            "search/map.html.j2",
            activities_page=activities_page,
            total=total,
            page=page,
            per_page=per_page,
            total_pages=total_pages,
            pagination_first=pagination_first,
            pagination_last=pagination_last,
            total_elapsed_time=total_elapsed_time,
            total_distance_km=total_distance_km,
            total_elevation_gain_m=total_elevation_gain_m,
            aggregate_map_count=min(total, aggregate_map_activity_cap),
            **search_vars,
        )

    @blueprint.route("/map/aggregate.geojson")
    def map_aggregate_geojson() -> ResponseReturnValue:
        query = query_from_request()
        activities = query.sorted_activities()
        activity_ids = (
            activities["id"].head(aggregate_map_activity_cap).tolist()
            if len(activities)
            else []
        )
        rank = {activity_id: i for i, activity_id in enumerate(activity_ids)}
        ui_config = config_accessor.ui()
        features = []
        if dimension := dimension_from_request():
            coloring = dimension.coloring(query.activity_ids())
            colors = {
                id: activity_color(coloring, weights)
                for id, weights in dimension.weights(activity_ids).items()
            }
        else:
            cmap = colormaps["Dark2"]
            colors = {id: to_hex(cmap(rank[id] % 8)) for id in activity_ids}
        for activity in sorted(
            DB.session.scalars(
                sqlalchemy.select(Activity).where(Activity.id.in_(activity_ids))
            ).all(),
            key=lambda activity: rank[activity.id],
        ):
            time_series = apply_privacy_zones_to_tracks_if_enabled(
                activity.time_series, ui_config
            )
            feature = make_track_feature(
                time_series,
                activity_id=activity.id,
                activity_name=activity.name,
                color=colors[activity.id],
            )
            if feature:
                features.append(feature)
        return Response(
            geojson.dumps(geojson.FeatureCollection(features=features)),
            mimetype="application/json",
        )

    @blueprint.route("/query/suggest")
    def query_suggest() -> ResponseReturnValue:
        suggestions = suggest_values(
            request.args.get("key", ""), request.args.get("prefix", "")
        )
        return jsonify([dataclasses.asdict(suggestion) for suggestion in suggestions])

    return blueprint
