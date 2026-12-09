"""Types of the values in an activity query.

Each field converts between the values a user types, the JSON that is stored, and
the SQL that selects the activities.
"""

import dataclasses
import datetime
import difflib
import math
import re
from collections import defaultdict
from collections.abc import Callable
from typing import Any, Protocol

import numpy as np
import sqlalchemy as sa
from flask_babel import gettext as _
from sqlalchemy.orm import InstrumentedAttribute

from .datamodel import DB, Activity, ActivityTile
from .tiles import compute_tile_float

EARTH_CIRCUMFERENCE_M = 40_075_016.7
MAX_TILE_ZOOM = 19
DEFAULT_RADIUS_M = 1000.0

ID_PATTERN = re.compile(r"#(\d+)")
NUMBER = r"\d+(?:[.,]\d+)?"
DECIMAL = r"\d+(?:\.\d+)?"
DATE_PATTERN = re.compile(r"(\d{4})(?:-(\d{1,2})(?:-(\d{1,2}))?)?")
COMPARISON_PATTERN = re.compile(r"(>=|<=|>|<)\s*(.+)")
TILE_PATTERN = re.compile(r"(\d+)/(\d+)/(\d+)(?:~(\d+))?")
NEAR_PATTERN = re.compile(rf"(-?{DECIMAL})\s*,\s*(-?{DECIMAL})(?:~({DECIMAL})(km|m)?)?")

type Clause = sa.ColumnElement[bool]


class QueryError(ValueError):
    pass


class Field(Protocol):
    def parse(self, values: list[str]) -> Any: ...

    def render(self, value: Any) -> list[str]: ...

    def clause(self, value: Any) -> Clause: ...


class NameField:
    """Text in the name; a leading ``=`` makes it case-sensitive."""

    def parse(self, values: list[str]) -> str | dict[str, str]:
        (text,) = values
        if text.startswith("=") and len(text) > 1:
            return {"case": text[1:]}
        return text

    def render(self, value: str | dict[str, str]) -> list[str]:
        return [value if isinstance(value, str) else f"={value['case']}"]

    def clause(self, value: str | dict[str, str]) -> Clause:
        if isinstance(value, str):
            return Activity.name.icontains(value, autoescape=True)
        # SQLite's `LIKE` ignores the case, hence `contains` would not do.
        return sa.func.instr(Activity.name, value["case"]) > 0


@dataclasses.dataclass(frozen=True)
class TextField:
    column: InstrumentedAttribute

    def parse(self, values: list[str]) -> list[str]:
        return sorted(set(values))

    def render(self, value: list[str]) -> list[str]:
        return value

    def clause(self, value: list[str]) -> Clause:
        return self.column.in_(value)


@dataclasses.dataclass(frozen=True)
class ReferenceField:
    """Other database objects, typed by name and stored by ID.

    A name stands for all the objects bearing it. Where the name is not enough to
    single out the stored IDs, the text has ``#ID`` instead.
    """

    model: type[DB.Model]
    name: InstrumentedAttribute
    criterion: Callable[[list[int]], Clause]

    def _ids_by_name(self) -> dict[str, set[int]]:
        result: dict[str, set[int]] = defaultdict(set)
        for id, name in DB.session.execute(sa.select(self.model.id, self.name)):
            result[name].add(id)
        return result

    def parse(self, values: list[str]) -> list[int]:
        ids_by_name = self._ids_by_name()
        result: set[int] = set()
        for value in values:
            if match := ID_PATTERN.fullmatch(value):
                result.add(int(match[1]))
            else:
                result |= _resolve(value, ids_by_name)
        return sorted(result)

    def render(self, value: list[int]) -> list[str]:
        remaining = set(value)
        result = []
        for name, ids in sorted(self._ids_by_name().items()):
            if ids <= remaining and is_typeable(name):
                result.append(name)
                remaining -= ids
        return result + [f"#{id}" for id in sorted(remaining)]

    def clause(self, value: list[int]) -> Clause:
        return self.criterion(value)


def is_typeable(name: str) -> bool:
    return bool(name) and '"' not in name and not ID_PATTERN.fullmatch(name)


def _resolve(value: str, ids_by_name: dict[str, set[int]]) -> set[int]:
    if value in ids_by_name:
        return ids_by_name[value]
    folded: dict[str, set[int]] = defaultdict(set)
    original: dict[str, str] = {}
    for name, ids in ids_by_name.items():
        folded[name.casefold()] |= ids
        original[name.casefold()] = name
    if ids := folded.get(value.casefold()):
        return ids
    candidates = difflib.get_close_matches(value.casefold(), folded)
    if candidates:
        raise QueryError(
            _(
                "“%(value)s” does not exist. Did you mean %(candidates)s?",
                value=value,
                candidates=", ".join(f"“{original[c]}”" for c in candidates),
            )
        )
    raise QueryError(_("“%(value)s” does not exist.", value=value))


@dataclasses.dataclass(frozen=True)
class ActivityIdField:
    criterion: Callable[[list[int]], Clause]

    def parse(self, values: list[str]) -> list[int]:
        result = set()
        for value in values:
            if not value.removeprefix("#").isdecimal():
                raise QueryError(
                    _("“%(value)s” is not the ID of an activity.", value=value)
                )
            result.add(int(value.removeprefix("#")))
        return sorted(result)

    def render(self, value: list[int]) -> list[str]:
        return list(map(str, value))

    def clause(self, value: list[int]) -> Clause:
        return self.criterion(value)


class DateField:
    """Half-open range ``{"ge": …, "lt": …}`` of ISO dates."""

    def parse(self, values: list[str]) -> dict[str, str]:
        (text,) = values
        ge: datetime.date | None = None
        lt: datetime.date | None = None
        if ".." in text:
            first, last = text.split("..", 1)
            if not first and not last:
                raise _invalid_date(text)
            if first:
                ge = _parse_date_unit(first)[0]
            if last:
                lt = _parse_date_unit(last)[1]
        elif match := COMPARISON_PATTERN.fullmatch(text):
            begin, end = _parse_date_unit(match[2])
            match match[1]:
                case ">":
                    ge = end
                case ">=":
                    ge = begin
                case "<":
                    lt = begin
                case "<=":
                    lt = end
        else:
            ge, lt = _parse_date_unit(text)
        bounds = {"ge": ge, "lt": lt}
        return {key: date.isoformat() for key, date in bounds.items() if date}

    def render(self, value: dict[str, str]) -> list[str]:
        first = value.get("ge", "")
        last = ""
        if "lt" in value:
            lt = datetime.date.fromisoformat(value["lt"])
            last = (lt - datetime.timedelta(days=1)).isoformat()
        for length in (len("2025"), len("2025-03"), len("2025-03-14")):
            begin, end = first[:length], last[:length]
            text = begin if begin == end else f"{begin}..{end}"
            if self.parse([text]) == value:
                break
        return [text]

    def clause(self, value: dict[str, str]) -> Clause:
        clauses = []
        if "ge" in value:
            clauses.append(
                Activity.start >= datetime.datetime.fromisoformat(value["ge"])
            )
        if "lt" in value:
            clauses.append(
                Activity.start < datetime.datetime.fromisoformat(value["lt"])
            )
        return sa.and_(sa.true(), *clauses)


def _invalid_date(text: str) -> QueryError:
    return QueryError(
        _(
            "“%(value)s” is not a date. Use 2025, 2025-03, 2025-03-14, or a range like 2024-01..2024-06.",
            value=text,
        )
    )


def _parse_date_unit(text: str) -> tuple[datetime.date, datetime.date]:
    """First day of the year, month, or day, and the first day after it."""
    match = DATE_PATTERN.fullmatch(text.strip())
    if not match:
        raise _invalid_date(text)
    year, month, day = (int(group) if group else None for group in match.groups())
    try:
        if year < 1900:
            raise _invalid_date(text)
        if month is None:
            return datetime.date(year, 1, 1), datetime.date(year + 1, 1, 1)
        if day is None:
            return datetime.date(year, month, 1), datetime.date(
                year + month // 12, month % 12 + 1, 1
            )
        date = datetime.date(year, month, day)
        return date, date + datetime.timedelta(days=1)
    except ValueError:
        raise _invalid_date(text) from None


COMPARISONS = {
    ">": "gt",
    ">=": "ge",
    "<": "lt",
    "<=": "le",
}


def _decimal(number: float) -> str:
    """Shortest decimal that parses to the same number, without an exponent."""
    return np.format_float_positional(number, trim="-")


@dataclasses.dataclass(frozen=True)
class NumberField:
    column: InstrumentedAttribute
    unit: str

    def _number(self, text: str, whole: str) -> float:
        text = text.strip().removesuffix(self.unit).strip()
        if not re.fullmatch(NUMBER, text):
            raise QueryError(
                _(
                    "“%(value)s” is not a range of numbers. Use >50, <10, or 20..50.",
                    value=whole,
                )
            )
        return float(text.replace(",", "."))

    def parse(self, values: list[str]) -> dict[str, float]:
        (text,) = values
        if match := COMPARISON_PATTERN.fullmatch(text):
            return {COMPARISONS[match[1]]: self._number(match[2], text)}
        first, separator, last = text.partition("..")
        bounds = {"ge": first, "le": last}
        if not separator or not (first or last):
            self._number("", text)
        return {
            key: self._number(bound, text) for key, bound in bounds.items() if bound
        }

    def render(self, value: dict[str, float]) -> list[str]:
        if len(value) == 2:
            return [f"{_decimal(value['ge'])}..{_decimal(value['le'])}"]
        ((key, number),) = value.items()
        sign = next(sign for sign, name in COMPARISONS.items() if name == key)
        return [f"{sign}{_decimal(number)}"]

    def clause(self, value: dict[str, float]) -> Clause:
        clauses = []
        for key, number in value.items():
            match key:
                case "gt":
                    clauses.append(self.column > number)
                case "ge":
                    clauses.append(self.column >= number)
                case "lt":
                    clauses.append(self.column < number)
                case "le":
                    clauses.append(self.column <= number)
        return sa.and_(sa.true(), *clauses)


class TileField:
    """Explorer tiles ``zoom/x/y~radius``, with the radius in tiles."""

    def parse(self, values: list[str]) -> list[str]:
        return sorted({self._normalize(value) for value in values})

    def _normalize(self, value: str) -> str:
        match = TILE_PATTERN.fullmatch(value)
        if not match or int(match[1]) > MAX_TILE_ZOOM:
            raise QueryError(
                _(
                    "“%(value)s” is not a tile. Use zoom/x/y, e.g. 14/8530/5500.",
                    value=value,
                )
            )
        zoom, x, y, radius = (int(group or 0) for group in match.groups())
        return f"{zoom}/{x}/{y}" + (f"~{radius}" if radius else "")

    def render(self, value: list[str]) -> list[str]:
        return value

    def clause(self, value: list[str]) -> Clause:
        return _passes_through(sa.or_(*map(self._tile_clause, value)))

    def _tile_clause(self, value: str) -> Clause:
        match = TILE_PATTERN.fullmatch(value)
        assert match
        zoom, x, y, radius = (int(group or 0) for group in match.groups())
        return sa.and_(
            ActivityTile.zoom == zoom,
            ActivityTile.tile_x.between(x - radius, x + radius),
            ActivityTile.tile_y.between(y - radius, y + radius),
        )


class NearField:
    """Circle ``{"lat": …, "lon": …, "radius_m": …}``, approximated with tiles."""

    def parse(self, values: list[str]) -> dict[str, float]:
        (text,) = values
        match = NEAR_PATTERN.fullmatch(text)
        if not match or abs(float(match[1])) > 85 or abs(float(match[2])) > 180:
            raise QueryError(
                _(
                    "“%(value)s” is not a point. Use latitude,longitude~radius, e.g. 50.73,7.10~2km.",
                    value=text,
                )
            )
        radius_m = DEFAULT_RADIUS_M
        if match[3]:
            radius_m = float(match[3]) * (1 if match[4] == "m" else 1000)
        return {
            "lat": float(match[1]),
            "lon": float(match[2]),
            "radius_m": radius_m,
        }

    def render(self, value: dict[str, float]) -> list[str]:
        radius_m = value["radius_m"]
        radius = (
            f"{_decimal(radius_m)}m"
            if radius_m < 1000
            else f"{_decimal(radius_m / 1000)}km"
        )
        return [f"{_decimal(value['lat'])},{_decimal(value['lon'])}~{radius}"]

    def clause(self, value: dict[str, float]) -> Clause:
        zoom, columns = tiles_in_circle(value["lat"], value["lon"], value["radius_m"])
        return _passes_through(
            sa.and_(
                ActivityTile.zoom == zoom,
                sa.or_(
                    *[
                        sa.and_(
                            ActivityTile.tile_x == x,
                            ActivityTile.tile_y.between(y_min, y_max),
                        )
                        for x, y_min, y_max in columns
                    ]
                ),
            )
        )


def tiles_in_circle(
    lat: float, lon: float, radius_m: float
) -> tuple[int, list[tuple[int, int, int]]]:
    """Zoom level and ``(x, y_min, y_max)`` columns of tiles touching the circle."""
    for zoom in reversed(range(MAX_TILE_ZOOM + 1)):
        tile_size_m = EARTH_CIRCUMFERENCE_M * math.cos(math.radians(lat)) / 2**zoom
        radius = radius_m / tile_size_m
        if radius <= 8:
            break
    center_x, center_y = compute_tile_float(lat, lon, zoom)
    columns = []
    for x in range(math.floor(center_x - radius), math.floor(center_x + radius) + 1):
        dx = max(0.0, x - center_x, center_x - (x + 1))
        dy = math.sqrt(max(0.0, radius**2 - dx**2))
        columns.append((x, math.floor(center_y - dy), math.floor(center_y + dy)))
    return zoom, columns


def _passes_through(tiles: Clause) -> Clause:
    return Activity.id.in_(sa.select(ActivityTile.activity_id).where(tiles))
