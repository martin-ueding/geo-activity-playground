import datetime

import pytest

from geo_activity_playground.core import api_import
from geo_activity_playground.core.api_import import (
    ArtifactStore,
    RateLimited,
    SyncCursor,
    UpstreamMetadata,
    is_known,
    retry_rate_limited,
)
from geo_activity_playground.core.datamodel import DB, Activity
from geo_activity_playground.core.import_exclusion import record_exclusion
from geo_activity_playground.core.pipeline import stage_file_metadata
from geo_activity_playground.core.sources import DateRange


def _add_activity(upstream_id: str, source: str | None) -> None:
    DB.session.add(Activity(name="Ride", upstream_id=upstream_id, source=source))
    DB.session.commit()


def test_is_known_respects_source(app_context) -> None:
    _add_activity("1", "strava")
    assert is_known("1", ["strava"])
    assert not is_known("1", ["hammerhead"])


def test_is_known_counts_activities_without_source(app_context) -> None:
    _add_activity("2", None)
    assert is_known("2", ["hammerhead"])


def test_is_known_counts_exclusions(app_context) -> None:
    record_exclusion("hammerhead", "3", "parse_error")
    assert is_known("3", ["hammerhead"])
    assert not is_known("3", ["strava"])


def test_sync_cursor_only_moves_forward(app_context) -> None:
    cursor = SyncCursor("hammerhead", DateRange())
    assert cursor.start is None
    cursor.advance("2026-02-01")
    cursor.advance("2026-01-01")
    assert cursor.start == "2026-02-01"


def test_sync_cursor_is_bypassed_by_date_range(app_context) -> None:
    SyncCursor("hammerhead", DateRange()).advance("2026-02-01")
    bounded = SyncCursor("hammerhead", DateRange("2020-01-01", "2020-12-31"))
    assert bounded.start == "2020-01-01"
    bounded.advance("2030-01-01")
    assert SyncCursor("hammerhead", DateRange()).start == "2026-02-01"


def test_artifact_store_round_trip(tmp_path) -> None:
    store = ArtifactStore(lambda: tmp_path, (".fit", ".gpx"))
    assert store.load("7") is None
    path = store.save("7", ".gpx", b"<gpx/>", {"name": "Walk"})
    assert path == tmp_path / "7.gpx"
    assert store.load("7") == (path, {"name": "Walk"})


def test_retry_rate_limited_waits_and_retries(monkeypatch: pytest.MonkeyPatch) -> None:
    sleeps: list[float] = []
    monkeypatch.setattr(api_import.time, "sleep", sleeps.append)
    attempts = iter([RateLimited(datetime.timedelta(seconds=5)), None])

    def attempt() -> str:
        if (error := next(attempts)) is not None:
            raise error
        return "done"

    assert retry_rate_limited("Test", attempt) == "done"
    assert sleeps == [5.0]


def test_upstream_device_reaches_file_layer() -> None:
    parsed = Activity(device_from_file="garmin venusq")
    UpstreamMetadata(device="Garmin Edge 530").apply_to(parsed)
    activity = Activity(device_from_file="stale")

    stage_file_metadata(activity, parsed)

    assert activity.device_from_file == "Garmin Edge 530"


def test_missing_device_clears_file_layer() -> None:
    activity = Activity(device_from_file="stale")

    stage_file_metadata(activity, Activity())

    assert activity.device_from_file is None
