"""Shared machinery for sources that pull activities from a remote API."""

import dataclasses
import datetime
import json
import logging
import pathlib
import time
from collections.abc import Callable, Collection

import pandas as pd
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from ..importers.activity_parsers import ActivityParseError, read_activity
from .datamodel import (
    DB,
    Activity,
    ActivityImportConfig,
    get_or_make_equipment,
    get_or_make_kind,
)
from .duplicate_matching import check_for_duplicate
from .import_exclusion import is_excluded, record_exclusion
from .paths import atomic_open
from .pipeline import ingest_parsed_activity, keep_trim_indices
from .sources import DateRange

logger = logging.getLogger(__name__)


class ApiAuthError(RuntimeError):
    """The credentials are missing, expired or revoked, so the user has to reconnect."""


class RateLimited(Exception):
    def __init__(self, retry_after: datetime.timedelta) -> None:
        super().__init__(f"Rate limited, retry after {retry_after}.")
        self.retry_after = retry_after


def retry_rate_limited[T](label: str, attempt: Callable[[], T]) -> T:
    while True:
        try:
            return attempt()
        except RateLimited as e:
            logger.warning(
                "%s rate limit hit, trying again in %s.", label, e.retry_after
            )
            time.sleep(e.retry_after.total_seconds())


def run_api_import(label: str, attempt: Callable[[], None]) -> None:
    """Run an import attempt, waiting out rate limits and skipping on auth failure."""
    try:
        retry_rate_limited(label, attempt)
    except ApiAuthError as e:
        logger.error(
            "%s API authentication failed, skipping this source. "
            "Please reconnect on the settings page. Details: %s",
            label,
            e,
        )


def is_known(upstream_id: str, sources: Collection[str]) -> bool:
    """Whether the upstream activity is already imported or excluded.

    Remote IDs of different services can collide, so only activities of the given
    sources count. Activities from before sources were recorded have none and are
    counted as well, so that they are not imported a second time.
    """
    if any(is_excluded(source, upstream_id) for source in sources):
        return True
    return (
        DB.session.scalar(
            sa.select(Activity.id)
            .where(
                Activity.upstream_id == upstream_id,
                sa.or_(Activity.source.in_(sources), Activity.source.is_(None)),
            )
            .limit(1)
        )
        is not None
    )


class ApiSyncCursor(DB.Model):
    """Where the incremental sync of a remote source resumes.

    The value is opaque to everything but the source, which compares values as
    strings, so it needs to be an ISO date or timestamp.
    """

    __tablename__ = "api_sync_cursors"

    source: Mapped[str] = mapped_column(sa.String, primary_key=True)
    value: Mapped[str] = mapped_column(sa.String, nullable=False)


class SyncCursor:
    """The incremental cursor of a source, bypassed by an explicit date range."""

    def __init__(self, source: str, date_range: DateRange) -> None:
        self._source = source
        self._date_range = date_range

    @property
    def start(self) -> str | None:
        if self._date_range.bounded:
            return self._date_range.begin
        row = DB.session.get(ApiSyncCursor, self._source)
        return row.value if row else None

    def advance(self, value: str) -> None:
        if self._date_range.bounded:
            return
        row = DB.session.get(ApiSyncCursor, self._source)
        if row is None:
            DB.session.add(ApiSyncCursor(source=self._source, value=value))
        elif value > row.value:
            row.value = value
        DB.session.commit()


@dataclasses.dataclass(frozen=True)
class UpstreamMetadata:
    """What the API states about an activity beyond its time series."""

    name: str | None = None
    kind: str | None = None
    equipment: str | None = None
    calories: float | None = None
    device: str | None = None

    def apply_to(self, parsed: Activity) -> None:
        if self.name:
            parsed.name = self.name
        if self.device:
            parsed.device_from_file = self.device
        if self.kind:
            parsed.kind = get_or_make_kind(self.kind)
        if self.equipment:
            parsed.equipment = get_or_make_equipment(self.equipment)


@dataclasses.dataclass(frozen=True)
class ArtifactStore:
    """Keeps the file and summary that the API handed out for each activity.

    Without them the ingest stage could never run again without going back to the
    API, so improved parsers could not reach activities that are already imported.
    """

    directory: Callable[[], pathlib.Path]
    suffixes: tuple[str, ...]

    def save(
        self, upstream_id: str, suffix: str, content: bytes, summary: dict
    ) -> pathlib.Path:
        assert suffix in self.suffixes, suffix
        path = self.directory() / f"{upstream_id}{suffix}"
        with atomic_open(path, "wb") as f:
            f.write(content)
        with atomic_open(self._summary_path(upstream_id), "w") as f:
            json.dump(summary, f)
        return path

    def load(self, upstream_id: str) -> tuple[pathlib.Path, dict] | None:
        summary_path = self._summary_path(upstream_id)
        if not summary_path.exists():
            return None
        for suffix in self.suffixes:
            path = self.directory() / f"{upstream_id}{suffix}"
            if path.exists():
                with open(summary_path) as f:
                    return path, json.load(f)
        return None

    def _summary_path(self, upstream_id: str) -> pathlib.Path:
        return self.directory() / f"{upstream_id}.json"


def _ingest(
    activity: Activity,
    parsed: Activity,
    time_series: pd.DataFrame,
    metadata: UpstreamMetadata,
    config: ActivityImportConfig,
    ingest_version: int,
    force_enrichment: bool = False,
) -> None:
    metadata.apply_to(parsed)
    keep_trim_indices(activity, time_series)
    ingest_parsed_activity(
        activity,
        parsed,
        time_series,
        config,
        ingest_version,
        force_enrichment=force_enrichment,
    )


def add_upstream_activity(
    source: str,
    upstream_id: str,
    parsed: Activity,
    time_series: pd.DataFrame,
    metadata: UpstreamMetadata,
    config: ActivityImportConfig,
    ingest_version: int,
) -> None:
    if len(time_series) == 0 or "latitude" not in time_series.columns:
        logger.warning(
            "Activity %s from %s has no geographic data, skipping.",
            upstream_id,
            source,
        )
        record_exclusion(source, upstream_id, "no_geo_data")
        return

    activity = Activity(upstream_id=upstream_id, source=source)
    if metadata.calories is not None:
        activity.calories = round(metadata.calories)
    _ingest(activity, parsed, time_series, metadata, config, ingest_version)
    if activity.id is None:
        return
    check_for_duplicate(activity, config)
    logger.info("Added activity %r from %s.", activity.name, source)


def import_artifact(
    source: str,
    upstream_id: str,
    path: pathlib.Path,
    metadata: UpstreamMetadata,
    config: ActivityImportConfig,
    ingest_version: int,
) -> None:
    try:
        parsed, time_series = read_activity(path)
    except ActivityParseError as e:
        logger.error("Could not parse %s: %s", path, e)
        record_exclusion(source, upstream_id, "parse_error", error_message=repr(e))
        return
    add_upstream_activity(
        source, upstream_id, parsed, time_series, metadata, config, ingest_version
    )


def reingest_parsed(
    activity: Activity,
    parsed: Activity,
    time_series: pd.DataFrame,
    metadata: UpstreamMetadata,
    config: ActivityImportConfig,
    ingest_version: int,
) -> None:
    _ingest(
        activity,
        parsed,
        time_series,
        metadata,
        config,
        ingest_version,
        force_enrichment=True,
    )


def reingest_from_store(
    activity: Activity,
    store: ArtifactStore,
    metadata_from_summary: Callable[[dict], UpstreamMetadata],
    config: ActivityImportConfig,
    ingest_version: int,
) -> bool:
    """Run the ingest stage again from the kept artifact and summary."""
    if not activity.upstream_id:
        return False
    loaded = store.load(activity.upstream_id)
    if loaded is None:
        logger.warning(
            "Cannot re-ingest activity %s from %s, its files are not kept.",
            activity.id,
            activity.source,
        )
        return False
    path, summary = loaded
    try:
        parsed, time_series = read_activity(path)
    except ActivityParseError:
        logger.exception("Could not parse %s.", path)
        return False
    reingest_parsed(
        activity,
        parsed,
        time_series,
        metadata_from_summary(summary),
        config,
        ingest_version,
    )
    return True
