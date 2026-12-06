import datetime
from types import SimpleNamespace

import fitdecode

from geo_activity_playground.core.datamodel import Kind
from geo_activity_playground.importers import activity_parsers


def test_read_activity_gpx_extracts_track_name_and_type(tmp_path, monkeypatch) -> None:
    path = tmp_path / "activity.gpx"
    path.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="pytest" xmlns="http://www.topografix.com/GPX/1/1">
  <trk>
    <name>Abendlauf</name>
    <type>running</type>
    <trkseg>
      <trkpt lat="49.0" lon="8.0">
        <ele>123.4</ele>
        <time>2026-01-01T18:00:00Z</time>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
""",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        activity_parsers, "get_or_make_kind", lambda name: Kind(name=name)
    )

    activity, timeseries = activity_parsers.read_activity(path)

    assert activity.name == "Abendlauf"
    assert activity.kind is not None
    assert activity.kind.name == "running"
    assert len(timeseries) == 1


def test_read_activity_gpx_without_track_metadata(tmp_path) -> None:
    path = tmp_path / "activity.gpx"
    path.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="pytest" xmlns="http://www.topografix.com/GPX/1/1">
  <trk>
    <trkseg>
      <trkpt lat="49.0" lon="8.0">
        <time>2026-01-01T18:00:00Z</time>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
""",
        encoding="utf-8",
    )

    activity, timeseries = activity_parsers.read_activity(path)

    assert activity.name is None
    assert activity.kind is None
    assert len(timeseries) == 1


def test_read_activity_gpx_heart_rate_with_garmin_namespace(tmp_path) -> None:
    path = tmp_path / "activity.gpx"
    path.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="pytest" xmlns="http://www.topografix.com/GPX/1/1" xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1">
  <trk>
    <trkseg>
      <trkpt lat="49.0" lon="8.0">
        <time>2026-01-01T18:00:00Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>111</gpxtpx:hr>
            <gpxtpx:cad>80</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
""",
        encoding="utf-8",
    )

    _, timeseries = activity_parsers.read_activity(path)

    assert timeseries["heartrate"].tolist() == [111]
    assert timeseries["cadence"].tolist() == [80]


def test_read_activity_gpx_heart_rate_with_fitotrack_namespace(tmp_path) -> None:
    path = tmp_path / "activity.gpx"
    path.write_text(
        """<?xml version='1.0' encoding='UTF-8'?>
<gpx creator="FitoTrack" version="1.1" xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1" xmlns="http://www.topografix.com/GPX/1/1">
  <trk>
    <trkseg>
      <trkpt lat="-37.75681201" lon="145.34619498">
        <extensions>
          <speed>0.0</speed>
          <wstxns1:TrackPointExtension xmlns:wstxns1="gpxtxp">
            <wstxns2:hr xmlns:wstxns2="gpxtpx">111</wstxns2:hr>
          </wstxns1:TrackPointExtension>
        </extensions>
        <time>2026-10-17T04:15:02.812Z</time>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
""",
        encoding="utf-8",
    )

    _, timeseries = activity_parsers.read_activity(path)

    assert timeseries["heartrate"].tolist() == [111]


def _fit_frame(
    name: str, units: dict[str, str] | None = None, **values
) -> SimpleNamespace:
    return SimpleNamespace(
        frame_type=fitdecode.FIT_FRAME_DATA,
        name=name,
        fields=[
            SimpleNamespace(name=key, value=value, units=(units or {}).get(key))
            for key, value in values.items()
        ],
    )


class _FakeFitReader:
    def __init__(self, frames: list[SimpleNamespace]) -> None:
        self.frames = frames

    def __call__(self, _file) -> "_FakeFitReader":
        return self

    def __enter__(self) -> list[SimpleNamespace]:
        return self.frames

    def __exit__(self, *args) -> None:
        pass


def test_read_fit_activity_takes_steps_from_session_before_laps(
    tmp_path, monkeypatch
) -> None:
    path = tmp_path / "activity.fit"
    path.write_bytes(b"")
    frames = [
        _fit_frame("session", total_strides=1513, total_calories=250),
        _fit_frame("lap", total_strides=658, total_calories=110),
        _fit_frame("lap", total_strides=655, total_calories=105),
        _fit_frame("lap", total_strides=200, total_calories=35),
    ]
    monkeypatch.setattr(fitdecode, "FitReader", _FakeFitReader(frames))

    activity, _ = activity_parsers.read_fit_activity(path, open)

    assert activity.steps == 3026
    assert activity.calories == 250


def test_read_fit_activity_keeps_zero_values(tmp_path, monkeypatch) -> None:
    path = tmp_path / "activity.fit"
    path.write_bytes(b"")
    frames = [
        _fit_frame(
            "record",
            units={"enhanced_speed": "m/s"},
            timestamp=datetime.datetime(2026, 1, 1, tzinfo=datetime.UTC),
            position_lat=600_000_000,
            position_long=100_000_000,
            enhanced_speed=0.0,
            cadence=0,
            power=0,
            enhanced_altitude=0.0,
        ),
        _fit_frame("workout", wkt_name=""),
    ]
    monkeypatch.setattr(fitdecode, "FitReader", _FakeFitReader(frames))

    activity, time_series = activity_parsers.read_fit_activity(path, open)

    assert time_series[["speed", "cadence", "power", "elevation"]].iloc[
        0
    ].to_list() == [
        0.0,
        0,
        0,
        0.0,
    ]
    assert activity.name is None


def test_read_fit_activity_takes_device_from_file_id(tmp_path, monkeypatch) -> None:
    path = tmp_path / "activity.fit"
    path.write_bytes(b"")
    frames = [
        _fit_frame("file_id", manufacturer="garmin", garmin_product="edge_530"),
        _fit_frame("device_info", manufacturer="garmin", garmin_product=3799),
    ]
    monkeypatch.setattr(fitdecode, "FitReader", _FakeFitReader(frames))

    activity, _ = activity_parsers.read_fit_activity(path, open)

    assert activity.device_from_file == "garmin edge_530"


def test_read_fit_activity_without_manufacturer_has_no_device(
    tmp_path, monkeypatch
) -> None:
    path = tmp_path / "activity.fit"
    path.write_bytes(b"")
    frames = [_fit_frame("file_id", type="course")]
    monkeypatch.setattr(fitdecode, "FitReader", _FakeFitReader(frames))

    activity, _ = activity_parsers.read_fit_activity(path, open)

    assert activity.device_from_file is None


def test_read_activity_fit_device_from_real_file(testdata_dir, monkeypatch) -> None:
    monkeypatch.setattr(
        activity_parsers, "get_or_make_kind", lambda name: Kind(name=name)
    )
    path = testdata_dir / "Local Files" / "Activities" / "2024-05-10-19-32-04.fit"

    activity, _ = activity_parsers.read_activity(path)

    assert activity.device_from_file == "garmin venusq"


def test_read_activity_gpx_takes_device_from_creator(tmp_path) -> None:
    path = tmp_path / "activity.gpx"
    path.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="OsmAnd~ 4.5.8" xmlns="http://www.topografix.com/GPX/1/1">
  <trk>
    <trkseg>
      <trkpt lat="49.0" lon="8.0">
        <time>2026-01-01T18:00:00Z</time>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
""",
        encoding="utf-8",
    )

    activity, _ = activity_parsers.read_activity(path)

    assert activity.device_from_file == "OsmAnd~ 4.5.8"


_TCX_TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<TrainingCenterDatabase xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <Activities>
    <Activity Sport="Biking">
      <Id>2026-01-01T18:00:00Z</Id>
      <Lap StartTime="2026-01-01T18:00:00Z">
        <TotalTimeSeconds>1</TotalTimeSeconds>
        <DistanceMeters>0</DistanceMeters>
        <Calories>0</Calories>
        <Intensity>Active</Intensity>
        <TriggerMethod>Manual</TriggerMethod>
        <Track>
          <Trackpoint>
            <Time>2026-01-01T18:00:00Z</Time>
            <Position>
              <LatitudeDegrees>49.0</LatitudeDegrees>
              <LongitudeDegrees>8.0</LongitudeDegrees>
            </Position>
          </Trackpoint>
        </Track>
      </Lap>
      {creator}
    </Activity>
  </Activities>
  {author}
</TrainingCenterDatabase>
"""


def test_read_activity_tcx_prefers_creator_over_author(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    path = tmp_path / "activity.tcx"
    path.write_text(
        _TCX_TEMPLATE.format(
            creator='<Creator xsi:type="Device_t"><Name>Edge 530</Name></Creator>',
            author='<Author xsi:type="Application_t"><Name>Garmin Connect</Name></Author>',
        ),
        encoding="utf-8",
    )

    activity, time_series = activity_parsers.read_activity(path)

    assert activity.device_from_file == "Edge 530"
    assert len(time_series) == 1


def test_read_activity_tcx_falls_back_to_author(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    path = tmp_path / "activity.tcx"
    path.write_text(
        _TCX_TEMPLATE.format(
            creator="",
            author='<Author xsi:type="Application_t"><Name>Garmin Connect</Name></Author>',
        ),
        encoding="utf-8",
    )

    activity, _ = activity_parsers.read_activity(path)

    assert activity.device_from_file == "Garmin Connect"
