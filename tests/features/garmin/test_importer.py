import io
import pathlib
import zipfile

import pytest
import sqlalchemy

from geo_activity_playground.core.api_import import SyncCursor
from geo_activity_playground.core.config import ConfigAccessor
from geo_activity_playground.core.datamodel import DB, Activity
from geo_activity_playground.core.sources import DateRange
from geo_activity_playground.features.garmin import importer
from geo_activity_playground.features.garmin.importer import (
    activity_list,
    extract_original,
    import_from_garmin_api,
    metadata_from_summary,
)
from geo_activity_playground.features.garmin.model import get_garmin_auth

SUMMARY = {
    "activityId": 123456,
    "activityName": "Evening Run",
    "activityType": {"typeKey": "running"},
    "startTimeLocal": "2022-05-29 15:53:35",
    "calories": 321.0,
}


def _zip(members: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        for name, content in members.items():
            zf.writestr(name, content)
    return buffer.getvalue()


@pytest.mark.parametrize(
    "payload",
    [[SUMMARY], {"activities": [SUMMARY]}, {"activityList": [SUMMARY]}],
)
def test_activity_list_accepts_all_shapes(payload) -> None:
    assert activity_list(payload) == [SUMMARY]


def test_activity_list_of_empty_response() -> None:
    assert activity_list(None) == []


def test_metadata_from_summary() -> None:
    metadata = metadata_from_summary(SUMMARY)
    assert metadata.name == "Evening Run"
    assert metadata.kind == "running"
    assert metadata.calories == 321.0


def test_extract_original_picks_activity_file() -> None:
    archive = _zip({"readme.txt": b"x", "123456_ACTIVITY.FIT": b"fit"})
    assert extract_original(archive) == (".fit", b"fit")


def test_extract_original_without_activity_file() -> None:
    with pytest.raises(ValueError):
        extract_original(_zip({"readme.txt": b"x"}))


class _FakeClient:
    def __init__(self, archive: bytes) -> None:
        self.archive = archive
        self.searches: list[dict] = []

    def __enter__(self):
        return self

    def __exit__(self, *_) -> None:
        pass

    def search_activities(self, **kwargs):
        self.searches.append(kwargs)
        return [SUMMARY] if kwargs["start"] == 0 else []

    def download_activity(self, activity_id: str) -> bytes:
        assert activity_id == "123456"
        return self.archive


def test_import_downloads_activity_and_advances_cursor(
    app_context, testdata_dir: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fit = (
        testdata_dir
        / "Local Files/Activities/2022-05-29-15-53-35_Laufen_Landal_Park.fit"
    )
    client = _FakeClient(_zip({"123456_ACTIVITY.fit": fit.read_bytes()}))
    monkeypatch.setattr(importer, "obtain_bearer_token", lambda _: "token")
    monkeypatch.setattr(importer, "GarminPersonalApiClient", lambda _: client)
    get_garmin_auth().api_key = "key"
    DB.session.commit()

    import_from_garmin_api(ConfigAccessor().activity_import(), DateRange())

    activity = DB.session.scalar(sqlalchemy.select(Activity))
    assert activity is not None
    assert (activity.source, activity.upstream_id) == ("garmin", "123456")
    assert activity.name == "Evening Run"
    assert SyncCursor("garmin", DateRange()).start == "2022-05-29"

    import_from_garmin_api(ConfigAccessor().activity_import(), DateRange())
    assert client.searches[-1]["start_date"] == "2022-05-29"
    assert len(DB.session.scalars(sqlalchemy.select(Activity)).all()) == 1
