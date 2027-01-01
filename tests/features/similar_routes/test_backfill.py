import datetime
import logging

import pandas as pd
import pytest
import sqlalchemy

from geo_activity_playground.core.datamodel import DB, Activity
from geo_activity_playground.features.similar_routes.backfill import (
    RouteDistanceBackfill,
)
from geo_activity_playground.features.similar_routes.blueprint import (
    find_similar_routes,
)
from geo_activity_playground.features.similar_routes.model import RouteDistance


def add_activity(name: str, day: int, time_series: pd.DataFrame) -> int:
    activity = Activity(
        name=name,
        time_series_uuid=f"uuid-{name}",
        start=datetime.datetime(2026, 9, day, 12),
    )
    DB.session.add(activity)
    DB.session.commit()
    time_series.to_parquet(activity.time_series_path)
    return activity.id


def run_until_idle(task: RouteDistanceBackfill) -> None:
    for _ in range(100):
        if not task.run_step():
            return
    raise AssertionError("The backfill did not finish.")


def distances() -> dict[tuple[int, int], RouteDistance]:
    return {
        (row.activity_id, row.reference_activity_id): row
        for row in DB.session.scalars(sqlalchemy.select(RouteDistance))
    }


@pytest.fixture
def activities(app_context, road) -> dict[str, int]:
    return {
        "full": add_activity("full", 1, road(0, 2000, 5)),
        "partial": add_activity("partial", 2, road(500, 1500, 7)),
        "far": add_activity("far", 3, road(0, 2000, 5, north_m=10_000)),
    }


def test_backfill_compares_all_pairs_both_ways(activities: dict[str, int]) -> None:
    run_until_idle(RouteDistanceBackfill())

    rows = distances()
    assert len(rows) == 6
    assert rows[activities["partial"], activities["full"]].p100 < 1
    assert rows[activities["full"], activities["partial"]].p100 > 400
    assert rows[activities["far"], activities["full"]].p50 is None
    assert rows[activities["full"], activities["far"]].p50 is None


def test_backfill_picks_up_new_activities(activities: dict[str, int], road) -> None:
    task = RouteDistanceBackfill()
    run_until_idle(task)

    newest = add_activity("newest", 4, road(0, 2000, 11))
    run_until_idle(task)

    rows = distances()
    assert len(rows) == 12
    assert rows[newest, activities["full"]].p100 < 1


BACKFILL_LOGGER = "geo_activity_playground.features.similar_routes.backfill"


def test_backfill_logs_progress_and_completion_once(
    activities: dict[str, int], road, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO, logger=BACKFILL_LOGGER)
    task = RouteDistanceBackfill()

    assert task.run_step()
    assert caplog.messages[-1].endswith("2 of 3.")
    assert task.run_step()
    assert caplog.messages[-1].endswith("3 of 3.")
    assert not task.run_step()
    completion = "Route distance backfill completed for 3 activities."
    assert caplog.messages[-1] == completion

    assert not task.run_step()
    assert caplog.messages.count(completion) == 1

    caplog.clear()
    add_activity("newest", 4, road(0, 2000, 11))
    run_until_idle(task)
    assert caplog.messages[-2].endswith("4 of 4.")
    assert caplog.messages[-1] == "Route distance backfill completed for 4 activities."
    assert not task.run_step()
    assert (
        caplog.messages.count("Route distance backfill completed for 4 activities.")
        == 1
    )


def test_backfill_does_not_log_completion_when_already_idle(
    activities: dict[str, int], caplog: pytest.LogCaptureFixture
) -> None:
    run_until_idle(RouteDistanceBackfill())
    caplog.set_level(logging.INFO, logger=BACKFILL_LOGGER)
    caplog.clear()

    task = RouteDistanceBackfill()
    assert not task.run_step()
    assert not task.run_step()
    assert not [record for record in caplog.records if record.name == BACKFILL_LOGGER]


def test_backfill_logs_completion_after_skipping_already_compared_activities(
    activities: dict[str, int], caplog: pytest.LogCaptureFixture
) -> None:
    run_until_idle(RouteDistanceBackfill())
    DB.session.execute(
        sqlalchemy.delete(RouteDistance).where(
            RouteDistance.activity_id == activities["partial"],
            RouteDistance.reference_activity_id == activities["far"],
        )
    )
    DB.session.commit()
    caplog.set_level(logging.INFO, logger=BACKFILL_LOGGER)
    caplog.clear()

    task = RouteDistanceBackfill()
    assert task.run_step()
    assert caplog.messages[-1].endswith("2 of 3.")
    assert not task.run_step()
    assert caplog.messages[-1] == "Route distance backfill completed for 3 activities."
    assert len(distances()) == 6


def test_similar_routes_respect_direction(activities: dict[str, int]) -> None:
    run_until_idle(RouteDistanceBackfill())

    def names(direction: str) -> list[str]:
        return [
            activity.name
            for activity, _ in find_similar_routes(
                activities["full"], "p95", direction, 100
            )
        ]

    assert names("min") == ["partial"]
    assert names("max") == []
    assert names("forward") == []
    assert names("backward") == ["partial"]


def test_similar_routes_sort_by_date(activities: dict[str, int], road) -> None:
    add_activity("later", 4, road(0, 2000, 5, north_m=30))
    run_until_idle(RouteDistanceBackfill())

    def names(sort: str) -> list[str]:
        return [
            activity.name
            for activity, _ in find_similar_routes(
                activities["full"], "p95", "min", 100, sort
            )
        ]

    assert names("distance") == ["partial", "later"]
    assert names("date") == ["later", "partial"]


def test_page_requires_both_tracks_to_lie_on_each_other_by_default(
    client, app_context, road
) -> None:
    long = add_activity("long", 1, road(0, 5000, 5))
    short = add_activity("short", 2, road(0, 500, 5))
    run_until_idle(RouteDistanceBackfill())

    response = client.get(f"/similar-routes/activity/{long}")
    assert response.status_code == 200
    assert f"/activity/{short}/plain.png" not in response.text
    response = client.get(f"/similar-routes/activity/{long}?direction=min")
    assert f"/activity/{short}/plain.png" in response.text


def test_deleting_an_activity_removes_its_distances(
    activities: dict[str, int],
) -> None:
    run_until_idle(RouteDistanceBackfill())

    DB.session.delete(DB.session.get(Activity, activities["partial"]))
    DB.session.commit()

    assert all(activities["partial"] not in pair for pair in distances())
    assert len(distances()) == 2


def test_page_renders_with_all_options(client, activities: dict[str, int]) -> None:
    run_until_idle(RouteDistanceBackfill())

    for direction in ["min", "max", "forward", "backward"]:
        for sort in ["distance", "date"]:
            response = client.get(
                f"/similar-routes/activity/{activities['full']}?quantile=p95&direction={direction}&sort={sort}"
            )
            assert response.status_code == 200
