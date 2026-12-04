import abc
import dataclasses
import pathlib
import typing

from .config import ConfigAccessor

if typing.TYPE_CHECKING:
    from .datamodel import Activity


@dataclasses.dataclass(frozen=True)
class DateRange:
    """Dates in `YYYY-MM-DD` format that limit the sync of a remote source."""

    begin: str | None = None
    end: str | None = None

    @property
    def bounded(self) -> bool:
        return self.begin is not None or self.end is not None


class ActivitySource(abc.ABC):
    """Abstract base class for an upstream source of activities."""

    @property
    @abc.abstractmethod
    def source(self) -> str:
        """Stable, unique source name stored on imported activities."""
        ...

    @property
    def ingest_version(self) -> int:
        """The version of the code that turns this source's artifact into an activity.

        Raise it when the extraction changes, and every activity of this source whose
        stamp lags behind is ingested again on the next scan. Sources that kept their
        raw artifact can do that offline; the others report the activity as stale.
        """
        return 1

    def reingest(
        self,
        activity: "Activity",  # noqa: ARG002
        config_accessor: ConfigAccessor,  # noqa: ARG002
    ) -> bool:
        """Run the ingest stage again from the kept artifact.

        Returns False when the artifact is gone, which leaves the activity stale
        rather than reaching out to a remote API behind the user's back.
        """
        return False

    @property
    def is_remote(self) -> bool:
        """Whether importing reaches out to a remote API."""
        return False

    @abc.abstractmethod
    def is_enabled(self, config_accessor: ConfigAccessor) -> bool:
        """Whether this source is currently configured and should run."""
        ...

    @abc.abstractmethod
    def import_activities(
        self,
        config_accessor: ConfigAccessor,
        date_range: DateRange,
    ) -> None:
        """Import activities from this source, limited to the range where it supports that."""
        ...


class DirectoryImportSource(ActivitySource):
    @property
    def source(self) -> str:
        return "directory"

    def is_enabled(self, config_accessor: ConfigAccessor) -> bool:  # noqa: ARG002
        return pathlib.Path("Activities").exists()

    @property
    def ingest_version(self) -> int:
        from ..features.directory_import.importer import INGEST_VERSION

        return INGEST_VERSION

    def import_activities(
        self,
        config_accessor: ConfigAccessor,
        date_range: DateRange,  # noqa: ARG002
    ) -> None:
        from ..features.directory_import.importer import import_from_directory

        import_from_directory(
            config_accessor.activity_import(),
            source=self.source,
        )

    def reingest(self, activity: "Activity", config_accessor: ConfigAccessor) -> bool:
        from ..features.directory_import.importer import reingest_activity

        return reingest_activity(activity, config_accessor.activity_import())
