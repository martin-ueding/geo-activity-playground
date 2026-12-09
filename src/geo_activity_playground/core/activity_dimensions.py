"""Properties of activities that maps can be colored by.

A dimension gives each activity weights on named layers: one layer per category, or
the moments of a continuous quantity. Painting every activity into its layers with
these weights yields the state from which the color of a pixel follows; the color of
a single activity follows from its weights alone.
"""

import dataclasses
import datetime
import math
import zoneinfo
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Mapping
from typing import Protocol

import numpy as np
import sqlalchemy as sa
from babel.dates import get_day_names
from flask_babel import format_decimal, get_locale
from flask_babel import gettext as _
from flask_babel import lazy_gettext as N_
from flask_babel.speaklater import LazyString
from matplotlib import colormaps
from matplotlib.colors import to_hex, to_rgb
from sqlalchemy.orm import InstrumentedAttribute

from ..features.places.model import Place, Stay, StayKind
from .activity_query import quote_value
from .datamodel import (
    DB,
    Activity,
    Equipment,
    Kind,
    Tag,
)
from .query_fields import is_typeable

# Checked for color vision deficiencies on light and dark backgrounds. The order
# matters, as neighbors have the largest contrast.
PALETTE = (
    "#338ced",
    "#e76624",
    "#00a888",
    "#d28e05",
    "#e24d8b",
    "#0aac23",
    "#9887ef",
    "#eb6263",
)
OTHER_COLOR = "#a0a0a0"
NONE_COLOR = "#6b6b6b"

# Category layers are prefixed, such that they are distinct from all the others.
CATEGORY_PREFIX = "="
NONE_LAYER = CATEGORY_PREFIX

EPOCH = datetime.datetime(1970, 1, 1)
DAY = datetime.timedelta(days=1)

type Weights = dict[str, float]
type Layers = Mapping[str, np.ndarray]
type Rows[T] = Callable[[], Iterable[tuple[int, T | None]]]


class Coloring(Protocol):
    def rgb(self, layers: Layers) -> np.ndarray: ...


class Dimension(Protocol):
    key: str
    label: LazyString

    def weights(self, activity_ids: Iterable[int]) -> dict[int, Weights]: ...

    def coloring(self, activity_ids: frozenset[int] | None) -> Coloring: ...


def activity_color(coloring: Coloring, weights: Weights) -> str:
    return to_hex(
        coloring.rgb({layer: np.asarray(weight) for layer, weight in weights.items()})
    )


@dataclasses.dataclass(frozen=True)
class Category:
    label: str
    color: str
    count: int
    term: str | None = None


@dataclasses.dataclass(frozen=True)
class CategoricalColoring:
    colors: dict[str, str]
    categories: list[Category]

    def rgb(self, layers: Layers) -> np.ndarray:
        """Mean of the category colors, weighted with the counts."""
        counts = {
            layer: count
            for layer, count in layers.items()
            if layer.startswith(CATEGORY_PREFIX)
        }
        colored = sum(
            np.multiply.outer(count, to_rgb(self.colors.get(layer, OTHER_COLOR)))
            for layer, count in counts.items()
        )
        return colored / np.maximum(sum(counts.values()), 1)[..., np.newaxis]


@dataclasses.dataclass(frozen=True)
class CategoricalDimension:
    key: str
    label: LazyString
    rows: Rows[str]
    describe: Callable[[str], str] = str
    predicate: str | None = None
    ordered: bool = False

    def _values(self) -> dict[int, set[str]]:
        result: dict[int, set[str]] = defaultdict(set)
        for id, value in self.rows():
            if value:
                result[id].add(value)
        return result

    def weights(self, activity_ids: Iterable[int]) -> dict[int, Weights]:
        values = self._values()
        return {
            id: {CATEGORY_PREFIX + value: 1.0 for value in sorted(values.get(id, {""}))}
            for id in activity_ids
        }

    def coloring(self, activity_ids: frozenset[int] | None) -> CategoricalColoring:
        values = self._values()
        if activity_ids is None:
            activity_ids = frozenset(DB.session.scalars(sa.select(Activity.id)))
        overall = Counter(value for group in values.values() for value in group)
        counts = Counter(value for id in activity_ids for value in values.get(id, {""}))
        num_none = counts.pop("", 0)

        ranking = sorted(overall, key=lambda value: (-overall[value], value))
        shown = sorted(
            counts, key=lambda value: (-counts[value], ranking.index(value))
        )[: len(PALETTE)]
        colors = _assign_colors(shown, ranking)

        categories = [
            Category(
                self.describe(value), colors[value], counts[value], self._term(value)
            )
            for value in (sorted(shown) if self.ordered else shown)
        ]
        num_other = counts.total() - sum(counts[value] for value in shown)
        if num_other:
            categories.append(Category(_("Other"), OTHER_COLOR, num_other))
        if num_none:
            categories.append(Category(_("None"), NONE_COLOR, num_none))
        return CategoricalColoring(
            {
                NONE_LAYER: NONE_COLOR,
                **{CATEGORY_PREFIX + value: color for value, color in colors.items()},
            },
            categories,
        )

    def _term(self, value: str) -> str | None:
        if self.predicate and is_typeable(value):
            return f"{self.predicate}:{quote_value(value)}"
        return None


def _assign_colors(shown: list[str], ranking: list[str]) -> dict[str, str]:
    """The overall most frequent values keep their color in every selection."""
    slots = {
        value: slot
        for slot, value in enumerate(ranking[: len(PALETTE)])
        if value in shown
    }
    free = iter(sorted(set(range(len(PALETTE))) - set(slots.values())))
    return {
        value: PALETTE[slots[value] if value in slots else next(free)]
        for value in shown
    }


@dataclasses.dataclass(frozen=True)
class ContinuousColoring:
    colormap: str
    low: float
    high: float
    low_label: str
    high_label: str
    cyclic: bool = False

    def rgb(self, layers: Layers) -> np.ndarray:
        """Color of the mean value."""
        count = layers.get("count", np.zeros(()))
        divisor = np.maximum(count, 1)
        if self.cyclic:
            angle = np.arctan2(
                layers.get("sin", np.zeros(())), layers.get("cos", np.zeros(()))
            )
            position = angle / (2 * np.pi) % 1
        else:
            mean = layers.get("sum", np.zeros(())) / divisor
            position = (mean - self.low) / ((self.high - self.low) or 1)
        colored = np.asarray(colormaps[self.colormap](np.asarray(position)))[..., :3]
        return np.where(
            np.asarray(count)[..., np.newaxis] > 0, colored, to_rgb(NONE_COLOR)
        )

    @property
    def stops(self) -> list[str]:
        return [to_hex(color) for color in colormaps[self.colormap](np.linspace(0, 1))]


@dataclasses.dataclass(frozen=True)
class ContinuousDimension:
    key: str
    label: LazyString
    rows: Rows[float]
    format: Callable[[float], str]

    def weights(self, activity_ids: Iterable[int]) -> dict[int, Weights]:
        values = {id: value for id, value in self.rows() if value is not None}
        return {
            id: {"count": 1.0, "sum": values[id]} if id in values else {}
            for id in activity_ids
        }

    def coloring(self, activity_ids: frozenset[int] | None) -> ContinuousColoring:
        """Outliers are clipped, as they would squash the range of all the others."""
        values = [
            value
            for id, value in self.rows()
            if value is not None and (activity_ids is None or id in activity_ids)
        ]
        low, high = np.percentile(values, [5, 95]) if values else (0.0, 1.0)
        return ContinuousColoring(
            "cool",
            float(low),
            float(high),
            f"≤ {self.format(low)}" if values else "",
            f"≥ {self.format(high)}" if values else "",
        )


@dataclasses.dataclass(frozen=True)
class CyclicDimension:
    """Fraction of a cycle, averaged as an angle."""

    key: str
    label: LazyString
    rows: Rows[float]
    low_label: str
    high_label: str

    def weights(self, activity_ids: Iterable[int]) -> dict[int, Weights]:
        angles = {
            id: 2 * math.pi * value for id, value in self.rows() if value is not None
        }
        return {
            id: (
                {"count": 1.0, "cos": math.cos(angles[id]), "sin": math.sin(angles[id])}
                if id in angles
                else {}
            )
            for id in activity_ids
        }

    def coloring(
        self,
        activity_ids: frozenset[int] | None,  # noqa: ARG002
    ) -> ContinuousColoring:
        return ContinuousColoring(
            "hsv", 0.0, 1.0, self.low_label, self.high_label, cyclic=True
        )


def _select(statement: sa.Select) -> Rows:
    return lambda: DB.session.execute(statement).tuples()


def _from_activity[T](
    function: Callable[..., T | None], *columns: InstrumentedAttribute
) -> Rows[T]:
    """Values computed from columns that must not be missing."""

    def rows() -> Iterable[tuple[int, T | None]]:
        for id, *values in DB.session.execute(sa.select(Activity.id, *columns)):
            yield id, None if None in values else function(*values)

    return rows


def _from_local_start[T](
    function: Callable[[datetime.datetime, float | None], T],
) -> Rows[T]:
    def rows() -> Iterable[tuple[int, T | None]]:
        for id, start, iana_timezone, latitude in DB.session.execute(
            sa.select(
                Activity.id,
                Activity.start,
                Activity.iana_timezone,
                Activity.start_latitude,
            )
        ):
            if start is None:
                yield id, None
            else:
                yield id, function(_to_local(start, iana_timezone), latitude)

    return rows


def _to_local(start: datetime.datetime, iana_timezone: str | None) -> datetime.datetime:
    return start.replace(tzinfo=datetime.UTC).astimezone(
        zoneinfo.ZoneInfo(iana_timezone or "UTC")
    )


def _season(start: datetime.datetime, latitude: float | None) -> str:
    """Meteorological season, 0 is spring."""
    season = (start.month - 3) % 12 // 3
    return str((season + 2) % 4 if latitude is not None and latitude < 0 else season)


def _season_name(season: str) -> str:
    return [_("Spring"), _("Summer"), _("Autumn"), _("Winter")][int(season)]


def _weekday_name(weekday: str) -> str:
    return get_day_names("wide", locale=get_locale())[int(weekday)]


def _hours(duration: datetime.timedelta) -> float:
    return duration.total_seconds() / 3600


def _speed(distance_km: float, duration: datetime.timedelta) -> float | None:
    return distance_km / _hours(duration) if duration else None


def _number(unit: str) -> Callable[[float], str]:
    return lambda value: f"{format_decimal(round(value, 1))} {unit}"


DIMENSIONS: list[Dimension] = [
    CategoricalDimension(
        "kind",
        N_("Kind"),
        _select(sa.select(Activity.id, Kind.name).join(Activity.kind)),
        predicate="kind",
    ),
    CategoricalDimension(
        "equipment",
        N_("Equipment"),
        _select(sa.select(Activity.id, Equipment.name).join(Activity.equipment)),
        predicate="equipment",
    ),
    CategoricalDimension(
        "device",
        N_("Recording device"),
        _select(sa.select(Activity.id, Activity.device_from_file)),
        predicate="device",
    ),
    CategoricalDimension(
        "tag",
        N_("Tag"),
        _select(sa.select(Activity.id, Tag.tag).join(Activity.tags)),
        predicate="tag",
    ),
    CategoricalDimension(
        "start",
        N_("Start place"),
        _select(
            sa.select(Stay.activity_id, Place.name)
            .join(Stay.place)
            .where(Stay.kind == StayKind.START)
        ),
        predicate="start",
    ),
    CategoricalDimension(
        "year",
        N_("Year"),
        _from_activity(lambda start: str(start.year), Activity.start),
        predicate="date",
        ordered=True,
    ),
    CategoricalDimension(
        "season",
        N_("Season"),
        _from_local_start(_season),
        describe=_season_name,
        ordered=True,
    ),
    CategoricalDimension(
        "weekday",
        N_("Day of week"),
        _from_local_start(lambda start, _latitude: str(start.weekday())),
        describe=_weekday_name,
        ordered=True,
    ),
    ContinuousDimension(
        "date",
        N_("Date"),
        _from_activity(lambda start: (start - EPOCH) / DAY, Activity.start),
        lambda days: (EPOCH + float(days) * DAY).date().isoformat(),
    ),
    CyclicDimension(
        "hour",
        N_("Time of day"),
        _from_local_start(
            lambda start, _latitude: (start.hour + start.minute / 60) / 24
        ),
        "0:00",
        "24:00",
    ),
    ContinuousDimension(
        "distance",
        N_("Distance"),
        _select(sa.select(Activity.id, Activity.distance_km)),
        _number("km"),
    ),
    ContinuousDimension(
        "duration",
        N_("Elapsed time"),
        _from_activity(_hours, Activity.elapsed_time),
        _number("h"),
    ),
    ContinuousDimension(
        "ascent",
        N_("Elevation gain"),
        _select(sa.select(Activity.id, Activity.elevation_gain)),
        _number("m"),
    ),
    ContinuousDimension(
        "speed",
        N_("Average moving speed"),
        _from_activity(_speed, Activity.distance_km, Activity.moving_time),
        _number("km/h"),
    ),
]

DIMENSIONS_BY_KEY = {dimension.key: dimension for dimension in DIMENSIONS}
