import contextlib
import datetime
import io
import logging
import pathlib
import zipfile
from collections.abc import Iterator

import requests
from garmin_personal_api import (
    GarminPersonalApiClient,
    GarminPersonalApiError,
    HttpError,
    PersonalApiAuthenticator,
)
from tqdm import tqdm

from ...core.api_import import (
    ApiAuthError,
    ArtifactStore,
    RateLimited,
    SyncCursor,
    UpstreamMetadata,
    import_artifact,
    is_known,
    reingest_from_store,
    run_api_import,
)
from ...core.datamodel import Activity, ActivityImportConfig
from ...core.import_exclusion import record_exclusion
from ...core.paths import garmin_bearer_token_path, garmin_original_dir
from ...core.sources import DateRange
from .model import get_garmin_auth

logger = logging.getLogger(__name__)

INGEST_VERSION = 1
SOURCE = "garmin"

ARTIFACTS = ArtifactStore(garmin_original_dir, (".fit", ".gpx", ".tcx"))
RATE_LIMIT_WAIT = datetime.timedelta(seconds=60)
PAGE_SIZE = 100


class GarminAuthError(ApiAuthError):
    pass


@contextlib.contextmanager
def _translate_errors() -> Iterator[None]:
    try:
        yield
    except HttpError as e:
        if e.status_code == 429:
            raise RateLimited(RATE_LIMIT_WAIT) from e
        if e.status_code in (401, 403):
            raise GarminAuthError(str(e)) from e
        raise


def obtain_bearer_token(api_key: str, force_refresh: bool = False) -> str:
    with (
        _translate_errors(),
        PersonalApiAuthenticator(
            bearer_token_cache_file=garmin_bearer_token_path()
        ) as authenticator,
    ):
        return authenticator.obtain_token(
            api_key, force_refresh=force_refresh
        ).access_token


def forget_bearer_token() -> None:
    garmin_bearer_token_path().unlink(missing_ok=True)


def import_from_garmin_api(config: ActivityImportConfig, date_range: DateRange) -> None:
    run_api_import("Garmin", lambda: _import(config, date_range))


def _import(config: ActivityImportConfig, date_range: DateRange) -> None:
    api_key = get_garmin_auth().api_key
    if not api_key:
        raise GarminAuthError("No Garmin API key configured.")
    cursor = SyncCursor(SOURCE, date_range)
    begin = cursor.start

    with (
        _translate_errors(),
        GarminPersonalApiClient(obtain_bearer_token(api_key)) as client,
    ):
        offset = 0
        newest_date: str | None = None
        complete = True
        while True:
            summaries = activity_list(
                client.search_activities(
                    start=offset,
                    limit=PAGE_SIZE,
                    start_date=begin,
                    end_date=date_range.end,
                )
            )
            for summary in tqdm(summaries, desc="Garmin activities", leave=False):
                upstream_id = str(summary["activityId"])
                if not is_known(upstream_id, [SOURCE]):
                    try:
                        with _translate_errors():
                            _import_one_activity(config, client, summary)
                    except (GarminPersonalApiError, requests.RequestException) as e:
                        logger.error(
                            "Failed to import Garmin activity %s: %s", upstream_id, e
                        )
                        complete = False
                        continue
                date = start_date(summary)
                if date and (newest_date is None or date > newest_date):
                    newest_date = date
            if len(summaries) < PAGE_SIZE:
                break
            offset += PAGE_SIZE

    if complete and newest_date:
        cursor.advance(newest_date)


def activity_list(payload: object) -> list[dict]:
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        return payload.get("activities") or payload.get("activityList") or []
    return []


def start_date(summary: dict) -> str | None:
    start = summary.get("startTimeLocal") or summary.get("startTimeGMT")
    return start[:10] if start else None


def metadata_from_summary(summary: dict) -> UpstreamMetadata:
    return UpstreamMetadata(
        name=summary.get("activityName") or None,
        kind=(summary.get("activityType") or {}).get("typeKey") or None,
        calories=summary.get("calories"),
    )


def extract_original(archive: bytes) -> tuple[str, bytes]:
    """Return the suffix and content of the activity file within the download."""
    with zipfile.ZipFile(io.BytesIO(archive)) as zf:
        for name in zf.namelist():
            suffix = pathlib.PurePath(name).suffix.lower()
            if suffix in ARTIFACTS.suffixes:
                return suffix, zf.read(name)
        raise ValueError(f"No activity file in download, members: {zf.namelist()}")


def reingest_garmin_activity(activity: Activity, config: ActivityImportConfig) -> bool:
    return reingest_from_store(
        activity, ARTIFACTS, metadata_from_summary, config, INGEST_VERSION
    )


def _import_one_activity(
    config: ActivityImportConfig, client: GarminPersonalApiClient, summary: dict
) -> None:
    upstream_id = str(summary["activityId"])
    logger.info(
        "Importing Garmin activity %s '%s' …",
        upstream_id,
        summary.get("activityName", ""),
    )
    try:
        suffix, content = extract_original(client.download_activity(upstream_id))
    except (zipfile.BadZipFile, ValueError) as e:
        logger.error("Cannot read download of Garmin activity %s: %s", upstream_id, e)
        record_exclusion(SOURCE, upstream_id, "parse_error", error_message=repr(e))
        return
    path = ARTIFACTS.save(upstream_id, suffix, content, summary)
    import_artifact(
        SOURCE,
        upstream_id,
        path,
        metadata_from_summary(summary),
        config,
        INGEST_VERSION,
    )
