import sqlalchemy

from ...core.config import ConfigAccessor
from ...core.datamodel import DB, Activity
from ...core.sources import ActivitySource, DateRange
from .importer import (
    INGEST_VERSION,
    SOURCE,
    import_from_garmin_api,
    reingest_garmin_activity,
)
from .model import GarminAuth


class GarminActivitySource(ActivitySource):
    @property
    def source(self) -> str:
        return SOURCE

    @property
    def is_remote(self) -> bool:
        return True

    @property
    def ingest_version(self) -> int:
        return INGEST_VERSION

    def is_enabled(self, config_accessor: ConfigAccessor) -> bool:  # noqa: ARG002
        auth = DB.session.scalar(sqlalchemy.select(GarminAuth).limit(1))
        return auth is not None and bool(auth.api_key)

    def reingest(self, activity: Activity, config_accessor: ConfigAccessor) -> bool:
        return reingest_garmin_activity(activity, config_accessor.activity_import())

    def import_activities(
        self,
        config_accessor: ConfigAccessor,
        date_range: DateRange,
    ) -> None:
        import_from_garmin_api(config_accessor.activity_import(), date_range)
