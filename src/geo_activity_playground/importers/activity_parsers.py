import datetime
import gzip
import logging
import pathlib
import xml.etree.ElementTree
from collections.abc import Iterator

import charset_normalizer
import dateutil.parser
import fitdecode.exceptions
import gpxpy.gpx
import pandas as pd
import tcxreader.tcxreader
import xmltodict

from ..core.datamodel import Activity, get_or_make_kind

logger = logging.getLogger(__name__)


class ActivityParseError(BaseException):
    pass


class NoGeoDataError(ActivityParseError):
    pass


def read_activity(path: pathlib.Path) -> tuple[Activity, pd.DataFrame]:
    suffixes = [s.lower() for s in path.suffixes]
    activity = Activity()

    if len(suffixes) == 0:
        raise ActivityParseError("File has no suffix, ignoring")

    if suffixes[-1] == ".gz":
        opener = gzip.open
        file_type = suffixes[-2]
    else:
        opener = open
        file_type = suffixes[-1]

    if file_type == ".gpx":
        try:
            activity, timeseries = read_gpx_activity(path, opener)
        except gpxpy.gpx.GPXException as e:
            if str(e) == "latitude is mandatory in None (got None)":
                raise NoGeoDataError() from e
            else:
                raise ActivityParseError("Syntax error while parsing GPX file") from e
        except UnicodeDecodeError as e:
            raise ActivityParseError("Encoding issue") from e
    elif file_type == ".fit":
        try:
            activity, timeseries = read_fit_activity(path, opener)
        except fitdecode.exceptions.FitError as e:
            raise ActivityParseError("Error in FIT file") from e
        except KeyError as e:
            raise ActivityParseError("Key error while parsing FIT file") from e
    elif file_type == ".tcx":
        try:
            activity, timeseries = read_tcx_activity(path, opener)
        except xml.etree.ElementTree.ParseError as e:
            raise ActivityParseError("Syntax error in TCX file") from e
    elif file_type in [".kml", ".kmz"]:
        timeseries = read_kml_activity(path, opener)
    elif file_type == ".csv":  # Simra csv export
        timeseries = read_simra_activity(path, opener)
    else:
        raise ActivityParseError(f"Unsupported file format: {file_type}")

    return activity, timeseries


def read_fit_activity(path: pathlib.Path, open) -> tuple[Activity, pd.DataFrame]:
    """
    {'timestamp': datetime.datetime(2023, 11, 11, 16, 29, 49, tzinfo=datetime.timezone.utc),
    'position_lat': <int>,
    'position_long': <int>,
    'gps_accuracy': 6,
    'enhanced_altitude': 517.2,
    'altitude': 517.2,
    'grade': 1.88,
    'distance': 4238.37,
    'heart_rate': 155,
    'calories': 253,
    'cadence': 76,
    'enhanced_speed': 3.972,
    'speed': 3.972,
    'temperature': -1,
    'ascent': 35,
    'descent': 11}
    """
    activity = Activity()
    rows = []
    with open(path, "rb") as f:
        with fitdecode.FitReader(f) as fit:
            for frame in fit:
                if frame.frame_type == fitdecode.FIT_FRAME_DATA:
                    fields = {
                        field.name: field
                        for field in frame.fields
                        if field.value is not None
                    }
                    values = {
                        field.name: field.value
                        for field in frame.fields
                        if field.value is not None
                    }
                    if (
                        "timestamp" in values
                        and values.get("position_lat", None)
                        and values.get("position_long", None)
                    ):
                        time = values["timestamp"]
                        if isinstance(time, datetime.datetime):
                            pass
                        elif time is None or isinstance(time, int):
                            time = None
                        else:
                            raise RuntimeError(f"Cannot parse time: {time} in {path}.")
                        row = {
                            "time": time,
                            "latitude": values["position_lat"] / ((2**32) / 360),
                            "longitude": values["position_long"] / ((2**32) / 360),
                        }
                        if "heart_rate" in fields:
                            row["heartrate"] = values["heart_rate"]
                        if "calories" in fields and isinstance(
                            values["calories"], float
                        ):
                            row["calories"] = values["calories"]
                        if "cadence" in fields:
                            row["cadence"] = values["cadence"]
                        if "power" in fields:
                            row["power"] = values["power"]
                        if "distance" in fields:
                            row["distance"] = values["distance"]
                        if "altitude" in fields:
                            row["elevation"] = values["altitude"]
                        if "enhanced_altitude" in fields:
                            row["elevation"] = _first_of_tuple(
                                values["enhanced_altitude"]
                            )
                        if "speed" in fields:
                            factor = _fit_speed_unit_factor(fields["speed"].units)
                            row["speed"] = values["speed"] * factor
                        if "enhanced_speed" in fields:
                            factor = _fit_speed_unit_factor(
                                fields["enhanced_speed"].units
                            )
                            row["speed"] = (
                                _first_of_tuple(values["enhanced_speed"]) * factor
                            )
                        if "grade" in fields:
                            row["grade"] = values["grade"]
                        if "temperature" in fields:
                            row["temperature"] = values["temperature"]
                        if "gps_accuracy" in fields:
                            row["gps_accuracy"] = values["gps_accuracy"]
                        rows.append(row)

                    if frame.name == "file_id" and activity.device_from_file is None:
                        activity.device_from_file = _fit_device_name(values)

                    # Additional meta data fields as documented in https://developer.garmin.com/fit/file-types/workout/.
                    if values.get("wkt_name"):
                        activity.name = values["wkt_name"]
                    if "sport" in fields:
                        kind_name = str(values["sport"])
                        if "sub_sport" in values:
                            kind_name += " " + str(values["sub_sport"])
                        activity.kind = get_or_make_kind(kind_name)
                    if frame.name == "session" and "total_calories" in fields:
                        activity.calories = (activity.calories or 0) + int(
                            str(values["total_calories"])
                        )
                    if frame.name == "session" and "total_strides" in fields:
                        activity.steps = (activity.steps or 0) + 2 * int(
                            values["total_strides"]
                        )

    return activity, pd.DataFrame.from_records(rows)


def _fit_device_name(file_id: dict) -> str | None:
    product = next(
        (
            file_id[key]
            for key in ("product_name", "garmin_product", "product")
            if key in file_id
        ),
        None,
    )
    parts = [str(part) for part in (file_id.get("manufacturer"), product) if part]
    return " ".join(parts) or None


def _fit_speed_unit_factor(unit: str) -> float:
    if unit == "m/s":
        return 3.6
    elif unit == "km/h":
        return 1.0
    else:
        raise ActivityParseError(f"Unknown speed unit {unit}")


def _first_of_tuple(value: float | tuple[float, float]) -> float:
    if isinstance(value, tuple):
        return float(value[0])
    else:
        return float(value)


def read_gpx_activity(path: pathlib.Path, open) -> tuple[Activity, pd.DataFrame]:
    activity = Activity()
    points = []
    with open(path, "rb") as f:
        content = f.read()

    try:
        gpx = gpxpy.parse(content)
    except UnicodeDecodeError:
        logger.warning(f"Cannot parse the following with UTF-8: {repr(content[:1000])}")
        decoded = str(charset_normalizer.from_bytes(content).best())
        gpx = gpxpy.parse(decoded)

    activity.device_from_file = gpx.creator or None
    for track in gpx.tracks:
        if activity.name is None and track.name:
            activity.name = track.name
        if activity.description is None and track.description:
            activity.description = track.description
        if activity.kind is None and track.type:
            activity.kind = get_or_make_kind(track.type)
        for segment in track.segments:
            for point in segment.points:
                if isinstance(point.time, datetime.datetime):
                    time = point.time
                elif isinstance(point.time, str):
                    time = dateutil.parser.parse(str(point.time))
                else:
                    time = None
                row = {
                    "time": time,
                    "latitude": point.latitude,
                    "longitude": point.longitude,
                    "elevation": point.elevation,
                }
                if point.extensions:
                    for ext in point.extensions:
                        if ext.tag == "power" and ext.text:
                            row["power"] = float(ext.text)
                        if (
                            ext.tag
                            == "{http://www.garmin.com/xmlschemas/TrackPointExtension/v1}TrackPointExtension"
                        ):
                            for datum in ext:
                                if (
                                    datum.tag
                                    == "{http://www.garmin.com/xmlschemas/TrackPointExtension/v1}hr"
                                ):
                                    row["heartrate"] = int(float(datum.text))
                                if (
                                    datum.tag
                                    == "{http://www.garmin.com/xmlschemas/TrackPointExtension/v1}cad"
                                ):
                                    row["cadence"] = int(float(datum.text))
                        if (
                            ext.tag
                            == "{http://www.garmin.com/xmlschemas/TrackPointExtension/v2}TrackPointExtension"
                        ):
                            for datum in ext:
                                if (
                                    datum.tag
                                    == "{http://www.garmin.com/xmlschemas/TrackPointExtension/v2}PowerInWatts"
                                    and datum.text
                                ):
                                    row["power"] = float(datum.text)

                points.append(row)
    df = pd.DataFrame(points)
    # Some files don't have elevation information. In these cases we remove the column.
    if "elevation" in df.columns and not df["elevation"].any():
        del df["elevation"]
    return activity, df


def read_tcx_activity(path: pathlib.Path, opener) -> tuple[Activity, pd.DataFrame]:
    """
    cadence = {NoneType} None
     distance = {float} 7.329999923706055
     elevation = {float} 2250.60009765625
     hr_value = {int} 87
     latitude = {float} 46.49582446552813
     longitude = {float} 15.50408081151545
     time = {datetime} 2020-12-26 15:14:28
     tpx_ext = {dict: 2} {'Speed': 0.7459999918937683, 'RunCadence': 58}
    """
    rows = []
    tcx_reader = tcxreader.tcxreader.TCXReader()

    with opener(path, "rb") as f:
        content = f.read().strip()

    stripped_file = pathlib.Path("Cache/temp.tcx")
    stripped_file.parent.mkdir(exist_ok=True)
    with open(stripped_file, "wb") as f:
        f.write(content)
    data = tcx_reader.read(str(stripped_file))
    stripped_file.unlink()

    activity = Activity()
    creator = xml.etree.ElementTree.fromstring(content).find(
        ".//{*}Activity/{*}Creator/{*}Name"
    )
    if creator is not None and creator.text:
        activity.device_from_file = creator.text.strip()
    elif data.author is not None and data.author.name:
        activity.device_from_file = data.author.name.strip()

    for trackpoint in data.trackpoints:
        if trackpoint.latitude and trackpoint.longitude:
            time = trackpoint.time
            assert isinstance(time, datetime.datetime)
            row = {
                "time": time,
                "latitude": trackpoint.latitude,
                "longitude": trackpoint.longitude,
            }
            if trackpoint.elevation:
                row["elevation"] = trackpoint.elevation
            if trackpoint.hr_value:
                row["heartrate"] = trackpoint.hr_value
            if trackpoint.cadence:
                row["cadence"] = trackpoint.cadence
            if trackpoint.tpx_ext.get("Watts"):
                row["power"] = float(trackpoint.tpx_ext["Watts"])
            if trackpoint.distance:
                row["distance"] = trackpoint.distance
            rows.append(row)
    return activity, pd.DataFrame(rows)


def read_kml_activity(path: pathlib.Path, opener) -> pd.DataFrame:
    with opener(path, "rb") as f:
        kml_dict = xmltodict.parse(f)
    doc = kml_dict["kml"]["Document"]
    rows = []
    lat = None
    lon = None
    elevation = None
    for keypoint_folder in _list_or_scalar(doc["Folder"]):
        for placemark in _list_or_scalar(keypoint_folder["Placemark"]):
            for track in _list_or_scalar(placemark.get("gx:Track", [])):
                for when, where in zip(track["when"], track["gx:coord"]):
                    time = dateutil.parser.parse(when)
                    parts = where.split(" ")
                    if len(parts) == 2:
                        lon, lat = parts
                        elevation = None
                    if len(parts) == 3:
                        lon, lat, elevation = parts
                    row = {
                        "time": time,
                        "latitude": float(lat),
                        "longitude": float(lon),
                    }
                    if elevation is not None:
                        row["elevation"] = float(elevation)
                    rows.append(row)
    return pd.DataFrame(rows)


def _list_or_scalar(thing) -> Iterator:
    if isinstance(thing, list):
        yield from thing
    else:
        yield thing


def read_simra_activity(path: pathlib.Path, opener) -> pd.DataFrame:
    data = pd.read_csv(path, header=1)
    data["time"] = data["timeStamp"].apply(
        lambda d: datetime.datetime.fromtimestamp(d / 1000)
    )
    data["time"] = data["time"]
    data = data.rename(columns={"lat": "latitude", "lon": "longitude"})
    return data.dropna(subset=["latitude"], ignore_index=True)[
        ["time", "latitude", "longitude"]
    ]
