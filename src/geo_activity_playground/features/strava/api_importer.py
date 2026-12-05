import collections.abc
import contextlib
import datetime
import logging
import pathlib
import pickle

import pandas as pd
import sqlalchemy
from stravalib import Client
from stravalib.exc import Fault, ObjectNotFound, RateLimitExceeded
from tqdm import tqdm

from ...core.api_import import (
    ApiAuthError,
    RateLimited,
    SyncCursor,
    UpstreamMetadata,
    add_upstream_activity,
    is_known,
    reingest_parsed,
    retry_rate_limited,
    run_api_import,
)
from ...core.config import ConfigAccessor
from ...core.datamodel import DB, Activity, ActivityImportConfig, materialize_metadata
from ...core.paths import (
    activity_extracted_time_series_dir,
    strava_api_dir,
    strava_last_activity_date_path,
)
from ...core.sources import DateRange
from ...core.tasks import get_state, set_state
from .model import StravaConfig
from .upstream import API_SOURCE, STRAVA_SOURCES

logger = logging.getLogger(__name__)


def get_current_access_token(config: StravaConfig) -> str:
    tokens = get_state(strava_api_dir() / "strava_tokens.json", None)
    if not tokens:
        logger.info("Create Strava access token …")
        client = Client()
        token_response = client.exchange_code_for_token(
            client_id=config.strava_client_id,
            client_secret=config.strava_client_secret,
            code=config.strava_client_code,
        )
        tokens = {
            "access": token_response["access_token"],
            "refresh": token_response["refresh_token"],
            "expires_at": token_response["expires_at"],
        }

    if tokens["expires_at"] < datetime.datetime.now().timestamp():
        logger.info("Renew Strava access token …")
        client = Client()
        token_response = client.refresh_access_token(
            client_id=config.strava_client_id,
            client_secret=config.strava_client_secret,
            refresh_token=tokens["refresh"],
        )
        tokens = {
            "access": token_response["access_token"],
            "refresh": token_response["refresh_token"],
            "expires_at": token_response["expires_at"],
        }

    set_state(strava_api_dir() / "strava_tokens.json", tokens)

    return tokens["access"]


def round_to_next_quarter_hour(date: datetime.datetime) -> datetime.datetime:
    previous_quarter = datetime.datetime(
        date.year, date.month, date.day, date.hour, date.minute // 15 * 15, 0
    )
    next_quarter = previous_quarter + datetime.timedelta(minutes=15)
    return next_quarter


@contextlib.contextmanager
def _translate_faults() -> collections.abc.Iterator[None]:
    """Strava's rate limit resets every quarter hour."""
    try:
        yield
    except (RateLimitExceeded, Fault) as e:
        if isinstance(e, Fault) and "Too Many Requests" not in str(e):
            raise ApiAuthError(str(e)) from e
        now = datetime.datetime.now()
        retry_after = round_to_next_quarter_hour(now) - now
        raise RateLimited(retry_after + datetime.timedelta(seconds=10)) from e


def refresh_activity_names_from_strava(config: StravaConfig) -> int:
    return retry_rate_limited(
        "Strava", lambda: _refresh_activity_names_from_strava_once(config)
    )


def _refresh_activity_names_from_strava_once(config: StravaConfig) -> int:
    with _translate_faults():
        return _refresh_activity_names(config)


def _refresh_activity_names(config: StravaConfig) -> int:
    client = Client(access_token=get_current_access_token(config))
    updated_names = 0
    page = 1

    while True:
        strava_activities = list(client.get_activities(page=page, per_page=200))
        if not strava_activities:
            break

        names_by_upstream_id = {
            str(activity.id): activity.name
            for activity in strava_activities
            if activity.id is not None and activity.name
        }
        if names_by_upstream_id:
            activities = DB.session.scalars(
                sqlalchemy.select(Activity).where(
                    Activity.upstream_id.in_(names_by_upstream_id.keys())
                )
            ).all()
            for activity in activities:
                updated_name = names_by_upstream_id[activity.upstream_id]
                if activity.name != updated_name:
                    logger.info(
                        "Updating activity %s name from %r to %r.",
                        activity.id,
                        activity.name,
                        updated_name,
                    )
                    activity.name_from_file = updated_name
                    materialize_metadata(activity)
                    updated_names += 1
            DB.session.commit()

        if len(strava_activities) < 200:
            break
        page += 1

    return updated_names


INGEST_VERSION = 2


def stored_summary_path(upstream_id: str) -> pathlib.Path:
    """Where the summary that the Strava API returned for this activity is cached."""
    return pathlib.Path("Cache") / "Strava Activity Metadata" / f"{upstream_id}.pickle"


def metadata_from_summary(
    strava_activity,
    gear_name: str | None = None,
    calories: float | None = None,
    device: str | None = None,
) -> UpstreamMetadata:
    return UpstreamMetadata(
        name=strava_activity.name,
        kind=str(strava_activity.type.root),
        equipment=gear_name,
        calories=calories,
        device=device,
    )


def reingest_strava_activity(activity: Activity, config: ActivityImportConfig) -> bool:
    """Run the ingest stage again from the cached summary and time series.

    Both are already on disk, so this needs no request to the API.
    """
    if not activity.upstream_id:
        return False
    summary_path = stored_summary_path(activity.upstream_id)
    time_series_path = (
        activity_extracted_time_series_dir() / f"{activity.upstream_id}.parquet"
    )
    if not summary_path.exists() or not time_series_path.exists():
        logger.warning(
            "Cannot re-ingest Strava activity %s, its cached files are gone.",
            activity.id,
        )
        return False

    with open(summary_path, "rb") as f:
        strava_activity = pickle.load(f)
    device = None
    if (detailed_path := detailed_activity_path(activity.upstream_id)).exists():
        with open(detailed_path, "rb") as f:
            device = pickle.load(f).device_name
    reingest_parsed(
        activity,
        Activity(),
        pd.read_parquet(time_series_path),
        metadata_from_summary(strava_activity, device=device),
        config,
        INGEST_VERSION,
    )
    return True


def import_from_strava_api(
    config_accessor: ConfigAccessor, date_range: DateRange
) -> None:
    run_api_import("Strava", lambda: _import(config_accessor, date_range))


def _migrate_legacy_cursor(cursor: SyncCursor) -> None:
    path = strava_last_activity_date_path()
    if path.exists():
        cursor.advance(get_state(path, None))
        path.unlink()


def _import(config_accessor: ConfigAccessor, date_range: DateRange) -> None:
    with _translate_faults():
        _import_activities(config_accessor, date_range)


def _import_activities(config_accessor: ConfigAccessor, date_range: DateRange) -> None:
    cursor = SyncCursor(API_SOURCE, date_range)
    _migrate_legacy_cursor(cursor)
    get_after = cursor.start or "2000-01-01T00:00:00Z"
    if date_range.begin:
        get_after = f"{date_range.begin}T00:00:00Z"

    gear_names: dict[str | None, str] = {None: "None"}
    config = config_accessor.activity_import()
    client = Client(access_token=get_current_access_token(config_accessor.strava()))

    for strava_activity in tqdm(
        client.get_activities(after=get_after), desc="Downloading Strava activities"
    ):
        logger.info(
            f"Examining Strava activity with ID {strava_activity.id} and name '{strava_activity.name}' …"
        )
        if (
            date_range.end
            and strava_activity.start_date is not None
            and str(strava_activity.start_date) > date_range.end
        ):
            logger.info(f"Reached {date_range.end}, stopping.")
            break

        upstream_id = str(strava_activity.id)
        if not is_known(upstream_id, STRAVA_SOURCES):
            _import_one_activity(config, client, strava_activity, gear_names)

        # Strava lists in ascending order, so everything before is done.
        if strava_activity.start_date is not None:
            cursor.advance(
                strava_activity.start_date.isoformat().replace("+00:00", "Z")
            )


def _import_one_activity(
    config: ActivityImportConfig,
    client: Client,
    strava_activity,
    gear_names: dict[str | None, str],
) -> None:
    cache_file = stored_summary_path(str(strava_activity.id))
    cache_file.parent.mkdir(exist_ok=True, parents=True)
    with open(cache_file, "wb") as f:
        pickle.dump(strava_activity, f)
    if strava_activity.gear_id not in gear_names:
        gear = client.get_gear(strava_activity.gear_id)
        gear_names[strava_activity.gear_id] = (
            f"{gear.name}" or f"{gear.brand_name} {gear.model_name}"
        )

    time_series_path = (
        activity_extracted_time_series_dir() / f"{strava_activity.id}.parquet"
    )
    if time_series_path.exists():
        time_series = pd.read_parquet(time_series_path)
    else:
        try:
            time_series = download_strava_time_series(strava_activity.id, client)
        except ObjectNotFound as e:
            logger.error(
                f"The activity {strava_activity.id} with name “{strava_activity.name}” cannot be found."
                f"Perhaps it is a manual activity without a time series. Ignoring. {e=}"
            )
            return
        time_series.name = strava_activity.id
        new_time = [
            strava_activity.start_date + datetime.timedelta(seconds=time)
            for time in time_series["time"]
        ]
        del time_series["time"]
        time_series["time"] = new_time
        time_series.to_parquet(time_series_path)

    detailed_activity = get_detailed_activity(strava_activity.id, client)
    add_upstream_activity(
        API_SOURCE,
        str(strava_activity.id),
        Activity(),
        time_series,
        metadata_from_summary(
            strava_activity,
            gear_names[strava_activity.gear_id],
            detailed_activity.calories,
            detailed_activity.device_name,
        ),
        config,
        INGEST_VERSION,
    )


def download_strava_time_series(activity_id: int, client: Client) -> pd.DataFrame:
    streams = client.get_activity_streams(
        activity_id, ["time", "latlng", "altitude", "heartrate", "temp"]
    )
    columns = {"time": streams["time"].data}
    if "latlng" in streams:
        columns["latitude"] = [elem[0] for elem in streams["latlng"].data]
        columns["longitude"] = [elem[1] for elem in streams["latlng"].data]
    for name in ["altitude", "heartrate"]:
        if name in streams:
            columns[name] = streams[name].data
    if "distance" in streams:
        columns["distance_km"] = pd.Series(streams["distance"].data) / 1000

    df = pd.DataFrame(columns)
    return df


def detailed_activity_path(activity_id: int | str) -> pathlib.Path:
    return pathlib.Path("Cache") / "Detailed Activities" / f"{activity_id}.pickle"


def get_detailed_activity(activity_id: int, client: Client):
    path = detailed_activity_path(activity_id)
    if path.exists():
        with open(path, "rb") as f:
            return pickle.load(f)

    detailed_activity = client.get_activity(activity_id)

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        pickle.dump(detailed_activity, f)

    return detailed_activity
