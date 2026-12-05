import datetime
import logging

import requests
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
from ...core.datamodel import DB, Activity, ActivityImportConfig
from ...core.paths import hammerhead_fit_dir
from ...core.sources import DateRange
from .model import HammerheadAuth, get_hammerhead_auth

logger = logging.getLogger(__name__)

INGEST_VERSION = 3
SOURCE = "hammerhead"

HAMMERHEAD_API_BASE = "https://api.hammerhead.io/v1"
HAMMERHEAD_OAUTH_SCOPE = "activity:read"


ARTIFACTS = ArtifactStore(hammerhead_fit_dir, (".fit",))
RATE_LIMIT_WAIT = datetime.timedelta(seconds=60)


class HammerheadAuthError(ApiAuthError):
    pass


def get_current_access_token() -> str:
    auth = get_hammerhead_auth()

    if not (auth.client_id and auth.client_secret):
        raise HammerheadAuthError("Hammerhead client_id/client_secret not configured.")

    if not auth.access_token or not auth.refresh_token or auth.expires_at is None:
        if not auth.client_code:
            raise HammerheadAuthError(
                "Missing Hammerhead authorization code; reconnect on the settings page."
            )
        logger.info("Exchange Hammerhead authorization code for access token …")
        exchange_code_for_token(auth)

    if auth.expires_at is None or auth.expires_at < datetime.datetime.now(
        datetime.UTC
    ).replace(tzinfo=None):
        logger.info("Refresh Hammerhead access token …")
        _refresh_token(auth)

    assert auth.access_token is not None
    return auth.access_token


def exchange_code_for_token(auth: HammerheadAuth) -> None:
    response = requests.post(
        f"{HAMMERHEAD_API_BASE}/auth/oauth/token",
        data={
            "grant_type": "authorization_code",
            "code": auth.client_code,
            "client_id": auth.client_id,
            "client_secret": auth.client_secret,
            "redirect_uri": auth.redirect_uri,
        },
        timeout=30,
    )
    if not response.ok:
        raise HammerheadAuthError(
            f"Hammerhead token exchange failed: {response.status_code} {response.text}"
        )
    _apply_token_response(auth, response.json())


def _refresh_token(auth: HammerheadAuth) -> None:
    response = requests.post(
        f"{HAMMERHEAD_API_BASE}/auth/oauth/token",
        data={
            "grant_type": "refresh_token",
            "refresh_token": auth.refresh_token,
            "client_id": auth.client_id,
            "client_secret": auth.client_secret,
        },
        timeout=30,
    )
    if not response.ok:
        raise HammerheadAuthError(
            f"Hammerhead token refresh failed: {response.status_code} {response.text}"
        )
    _apply_token_response(auth, response.json())


def _apply_token_response(auth: HammerheadAuth, payload: dict) -> None:
    expires_in = int(payload.get("expires_in", 3600))
    auth.access_token = payload["access_token"]
    auth.refresh_token = payload["refresh_token"]
    auth.expires_at = datetime.datetime.now(datetime.UTC).replace(
        tzinfo=None
    ) + datetime.timedelta(seconds=expires_in - 60)
    DB.session.commit()


def import_from_hammerhead_api(
    config: ActivityImportConfig, date_range: DateRange
) -> None:
    run_api_import("Hammerhead", lambda: _import(config, date_range))


def _import(config: ActivityImportConfig, date_range: DateRange) -> None:
    session = requests.Session()
    session.headers.update({"Authorization": f"Bearer {get_current_access_token()}"})
    cursor = SyncCursor(SOURCE, date_range)
    start_date = cursor.start

    page = 1
    per_page = 100
    newest_date: str | None = None
    complete = True

    while True:
        params: dict[str, object] = {"page": page, "perPage": per_page}
        if start_date:
            params["startDate"] = start_date
        response = session.get(
            f"{HAMMERHEAD_API_BASE}/api/activities", params=params, timeout=60
        )
        _raise_for_status(response, "listing Hammerhead activities")
        payload = response.json()
        activities = payload.get("data", payload.get("activities", []))
        if not activities:
            break

        for summary in tqdm(activities, desc=f"Hammerhead page {page}", leave=False):
            activity_id = str(summary["id"])
            created_at = summary.get("createdAt")
            if date_range.end and created_at and created_at[:10] > date_range.end:
                continue
            if not is_known(activity_id, [SOURCE]):
                try:
                    _import_one_activity(config, session, summary)
                except requests.HTTPError as e:
                    logger.error(
                        "Failed to import Hammerhead activity %s: %s", activity_id, e
                    )
                    complete = False
                    continue
            if created_at and (newest_date is None or created_at > newest_date):
                newest_date = created_at

        total_pages = payload.get("totalPages")
        if total_pages is not None and page >= total_pages:
            break
        if len(activities) < per_page:
            break
        page += 1

    if complete and newest_date:
        cursor.advance(newest_date[:10])


def _raise_for_status(response: requests.Response, action: str) -> None:
    if response.status_code == 429:
        raise RateLimited(RATE_LIMIT_WAIT)
    if response.status_code in (401, 403):
        raise HammerheadAuthError(
            f"Unauthorized {action}: {response.status_code} {response.text}"
        )
    response.raise_for_status()


def metadata_from_summary(stored: dict) -> UpstreamMetadata:
    summary = stored["summary"]
    activity_type = stored["detailed"].get("activityType") or summary.get(
        "activityType"
    )
    return UpstreamMetadata(
        name=summary.get("name") or None,
        kind=str(activity_type) if activity_type else None,
    )


def reingest_hammerhead_activity(
    activity: Activity, config: ActivityImportConfig
) -> bool:
    return reingest_from_store(
        activity, ARTIFACTS, metadata_from_summary, config, INGEST_VERSION
    )


def _import_one_activity(
    config: ActivityImportConfig, session: requests.Session, summary: dict
) -> None:
    activity_id = str(summary["id"])
    logger.info(
        "Importing Hammerhead activity %s '%s' …", activity_id, summary.get("name", "")
    )
    detailed = _get(session, f"/api/activities/{activity_id}").json()
    fit_bytes = _get(session, f"/api/activities/{activity_id}/file", 120).content
    stored = {"summary": summary, "detailed": detailed}
    path = ARTIFACTS.save(activity_id, ".fit", fit_bytes, stored)
    import_artifact(
        SOURCE, activity_id, path, metadata_from_summary(stored), config, INGEST_VERSION
    )


def _get(
    session: requests.Session, path: str, timeout: float = 60
) -> requests.Response:
    response = session.get(f"{HAMMERHEAD_API_BASE}{path}", timeout=timeout)
    _raise_for_status(response, f"fetching {path}")
    return response
