import dataclasses
import json
import re
from collections.abc import Callable
from enum import StrEnum
from typing import Any, Self

import pandas as pd
import sqlalchemy as sa
from flask_babel import gettext as _
from flask_babel import lazy_gettext as N_
from flask_babel.speaklater import LazyString

from ..features.places.model import Place, Stay, StayKind
from ..features.segments.model import Segment, SegmentMatch
from ..features.similar_routes.model import select_similar_routes
from .datamodel import DB, Activity, Equipment, Kind, Tag, query_activity_meta
from .query_fields import (
    ActivityIdField,
    Clause,
    DateField,
    Field,
    NameField,
    NearField,
    NumberField,
    QueryError,
    ReferenceField,
    TextField,
    TileField,
)
from .query_suggestions import (
    Suggester,
    Suggestion,
    no_suggestions,
    place_suggester,
    suggest_dates,
    suggest_devices,
    suggest_distances,
    suggest_equipment,
    suggest_kinds,
    suggest_limit,
    suggest_names,
    suggest_segments,
    suggest_sort,
    suggest_tags,
)

JSON_VERSION = 1

SORT_COLUMNS = {
    "date": Activity.start,
    "distance": Activity.distance_km,
    "duration": Activity.elapsed_time,
    "ascent": Activity.elevation_gain,
}
DEFAULT_SORT = "-date"

KEY_PATTERN = re.compile(r"([A-Za-z_]+):(.*)", re.DOTALL)


class Category(StrEnum):
    TEXT = "text"
    TIME = "time"
    CLASSIFICATION = "classification"
    NUMBERS = "numbers"
    PLACES = "places"
    MAP = "map"
    RESULT = "result"


CATEGORY_LABELS: dict[Category, LazyString] = {
    Category.TEXT: N_("Text"),
    Category.TIME: N_("Time"),
    Category.CLASSIFICATION: N_("Classification"),
    Category.NUMBERS: N_("Numbers"),
    Category.PLACES: N_("Places"),
    Category.MAP: N_("Map"),
    Category.RESULT: N_("Result"),
}


@dataclasses.dataclass(frozen=True)
class Predicate:
    key: str
    label: LazyString
    category: Category
    hint: LazyString
    field: Field | None = None
    suggest: Suggester = no_suggestions
    aliases: tuple[str, ...] = ()
    negatable: bool = True
    multiple: bool = True

    def describe(self) -> dict[str, Any]:
        return {
            "key": self.key,
            "label": str(self.label),
            "category": self.category.value,
            "categoryLabel": str(CATEGORY_LABELS[self.category]),
            "hint": str(self.hint),
            "aliases": list(self.aliases),
            "negatable": self.negatable,
            "multiple": self.multiple,
        }


def _place_field(kind: StayKind | None) -> ReferenceField:
    def criterion(ids: list[int]) -> Clause:
        stay = Stay.place_id.in_(ids)
        if kind is not None:
            stay &= Stay.kind == kind
        return Activity.stays.any(stay)

    return ReferenceField(Place, Place.name, criterion)


def _similar_ids(id: int) -> sa.Select:
    pairs = select_similar_routes(id).subquery()
    return sa.select(pairs.c.activity_id)


def _similar_to(ids: list[int]) -> Clause:
    return sa.or_(
        Activity.id.in_(ids),
        *[Activity.id.in_(_similar_ids(id)) for id in ids],
    )


PREDICATES: list[Predicate] = [
    Predicate(
        "name",
        N_("Name"),
        Category.TEXT,
        N_("Name contains the text"),
        NameField(),
        suggest_names,
        multiple=False,
    ),
    Predicate(
        "date",
        N_("Date"),
        Category.TIME,
        N_("Year, month, day, or range, e.g. 2025, 2025-03, 2024-01..2024-06"),
        DateField(),
        suggest_dates,
        multiple=False,
    ),
    Predicate(
        "kind",
        N_("Kind"),
        Category.CLASSIFICATION,
        N_("Activity kind"),
        ReferenceField(Kind, Kind.name, Activity.kind_id.in_),
        suggest_kinds,
    ),
    Predicate(
        "equipment",
        N_("Equipment"),
        Category.CLASSIFICATION,
        N_("Equipment used for the activity"),
        ReferenceField(Equipment, Equipment.name, Activity.equipment_id.in_),
        suggest_equipment,
        aliases=("eq",),
    ),
    Predicate(
        "device",
        N_("Recording device"),
        Category.CLASSIFICATION,
        N_("Device or app that recorded the activity"),
        TextField(Activity.device_from_file),
        suggest_devices,
    ),
    Predicate(
        "tag",
        N_("Tag"),
        Category.CLASSIFICATION,
        N_("Activity has one of the tags"),
        ReferenceField(Tag, Tag.tag, lambda ids: Activity.tags.any(Tag.id.in_(ids))),
        suggest_tags,
    ),
    Predicate(
        "distance",
        N_("Distance"),
        Category.NUMBERS,
        N_("Distance in km, e.g. >50, <10, 20..50"),
        NumberField(Activity.distance_km, "km"),
        suggest_distances,
        aliases=("dist",),
        multiple=False,
    ),
    Predicate(
        "start",
        N_("Start place"),
        Category.PLACES,
        N_("Activity starts at the place"),
        _place_field(StayKind.START),
        place_suggester(StayKind.START),
    ),
    Predicate(
        "end",
        N_("End place"),
        Category.PLACES,
        N_("Activity ends at the place"),
        _place_field(StayKind.END),
        place_suggester(StayKind.END),
    ),
    Predicate(
        "stop",
        N_("Stopped at place"),
        Category.PLACES,
        N_("Activity starts, ends, or stops at the place"),
        _place_field(None),
        place_suggester(None),
    ),
    Predicate(
        "tile",
        N_("Explorer tile"),
        Category.MAP,
        N_("Passes through tile zoom/x/y, optionally with radius, e.g. 14/8530/5500~2"),
        TileField(),
    ),
    Predicate(
        "near",
        N_("Near point"),
        Category.MAP,
        N_("Passes within a radius of a point, e.g. 50.73,7.10~2km"),
        NearField(),
        multiple=False,
    ),
    Predicate(
        "segment",
        N_("Segment"),
        Category.MAP,
        N_("Activity matches the segment"),
        ReferenceField(
            Segment,
            Segment.name,
            lambda ids: Activity.segment_matches.any(SegmentMatch.segment_id.in_(ids)),
        ),
        suggest_segments,
    ),
    Predicate(
        "similar",
        N_("Similar route"),
        Category.MAP,
        N_("Same route as the activity with this ID"),
        ActivityIdField(_similar_to),
    ),
    Predicate(
        "sort",
        N_("Sort"),
        Category.RESULT,
        N_("Order of the result; a leading minus sorts descending"),
        suggest=suggest_sort,
        negatable=False,
        multiple=False,
    ),
    Predicate(
        "limit",
        N_("Limit"),
        Category.RESULT,
        N_("Maximum number of activities"),
        suggest=suggest_limit,
        negatable=False,
        multiple=False,
    ),
]

PREDICATES_BY_KEY: dict[str, Predicate] = {
    name: predicate
    for predicate in PREDICATES
    for name in (predicate.key, *predicate.aliases)
}


def suggest_values(key: str, prefix: str) -> list[Suggestion]:
    if predicate := PREDICATES_BY_KEY.get(key):
        return predicate.suggest(prefix)
    return []


@dataclasses.dataclass(frozen=True)
class Term:
    key: str
    value: Any
    negated: bool = False

    @property
    def field(self) -> Field:
        field = PREDICATES_BY_KEY[self.key].field
        assert field is not None
        return field

    def __str__(self) -> str:
        multiple = PREDICATES_BY_KEY[self.key].multiple
        values = ",".join(
            quote_value(v, multiple) for v in self.field.render(self.value)
        )
        return f"{'-' if self.negated else ''}{self.key}:{values}"

    def to_json(self) -> dict[str, Any]:
        positive = {self.key: self.value}
        return {"not": positive} if self.negated else positive

    def clause(self) -> Clause:
        clause = self.field.clause(self.value)
        if self.negated:
            return sa.not_(sa.func.coalesce(clause, sa.false()))
        return clause


@dataclasses.dataclass(frozen=True)
class ActivityQuery:
    """Selection of activities. A query with errors matches nothing."""

    terms: tuple[Term, ...] = ()
    sort: str | None = None
    limit: int | None = None
    errors: tuple[str, ...] = ()

    @classmethod
    def parse(cls, text: str) -> Self:
        terms: list[Term] = []
        result: dict[str, Any] = {}
        errors: list[str] = []
        for token in _split_outside_quotes(text, str.isspace):
            try:
                negated, predicate, values = _parse_token(token)
                if not values:
                    continue
                if predicate.field:
                    value = predicate.field.parse(values)
                    terms.append(Term(predicate.key, value, negated))
                elif predicate.key in result:
                    raise QueryError(
                        _("“%(key)s” is given more than once.", key=predicate.key)
                    )
                else:
                    result[predicate.key] = _RESULT_PARSERS[predicate.key](values[0])
            except QueryError as error:
                errors.append(str(error))
        return cls(tuple(terms), errors=tuple(errors), **result)

    @classmethod
    def from_json(cls, text: str) -> Self:
        data = json.loads(text)
        terms: list[Term] = []
        errors: list[str] = []
        for entry in data.get("and", []):
            negated = "not" in entry
            ((key, value),) = (entry["not"] if negated else entry).items()
            if key in PREDICATES_BY_KEY:
                terms.append(Term(key, value, negated))
            else:
                errors.append(_unknown_filter(key))
        return cls(tuple(terms), data.get("sort"), data.get("limit"), tuple(errors))

    def to_json(self) -> str:
        """Canonical form; queries that differ only in notation have the same one."""
        entries = {
            (_PREDICATE_ORDER[term.key], term.negated, _dump(term.value)): term
            for term in self.terms
        }
        data: dict[str, Any] = {
            "v": JSON_VERSION,
            "and": [entries[key].to_json() for key in sorted(entries)],
        }
        if self.sort:
            data["sort"] = self.sort
        if self.limit:
            data["limit"] = self.limit
        return _dump(data)

    def __str__(self) -> str:
        parts = list(map(str, self.terms))
        if self.sort:
            parts.append(f"sort:{self.sort}")
        if self.limit:
            parts.append(f"limit:{self.limit}")
        return " ".join(parts)

    def __bool__(self) -> bool:
        return bool(self.terms or self.sort or self.limit or self.errors)

    def _clauses(self) -> list[Clause]:
        if self.errors:
            return [sa.false()]
        clauses = [term.clause() for term in self.terms]
        if self.limit is None:
            return clauses
        limited = (
            sa.select(Activity.id)
            .where(*clauses)
            .order_by(*self._order())
            .limit(self.limit)
        )
        return [Activity.id.in_(limited)]

    def _order(self) -> list[sa.ColumnElement]:
        sort = self.sort or DEFAULT_SORT
        column = SORT_COLUMNS[sort.removeprefix("-")]
        directed = column.desc() if sort.startswith("-") else column.asc()
        return [directed.nulls_last(), Activity.id]

    def activity_ids(self) -> frozenset[int] | None:
        """IDs of the matching activities, or ``None`` if all match.

        With ``None`` the callers can skip the ``IN`` clause and use cached
        results for all activities.
        """
        if not (self.terms or self.limit or self.errors):
            return None
        return frozenset(
            DB.session.scalars(sa.select(Activity.id).where(*self._clauses()))
        )

    def activities(self) -> pd.DataFrame:
        """Matching activities in chronological order."""
        return query_activity_meta(self._clauses())

    def sorted_activities(self) -> pd.DataFrame:
        """Matching activities in the order that the query asks for."""
        return query_activity_meta(self._clauses(), self._order())


def _dump(data: Any) -> str:
    return json.dumps(data, sort_keys=True, ensure_ascii=False)


_PREDICATE_ORDER = {predicate.key: i for i, predicate in enumerate(PREDICATES)}


def _unknown_filter(key: str) -> str:
    return _("There is no filter “%(key)s”.", key=key)


def _parse_token(token: str) -> tuple[bool, Predicate, list[str]]:
    negated = token.startswith("-")
    rest = token.removeprefix("-")
    if match := KEY_PATTERN.fullmatch(rest):
        key, raw = match[1].lower(), match[2]
    else:
        key, raw = "name", rest
    predicate = PREDICATES_BY_KEY.get(key)
    if predicate is None:
        raise QueryError(_unknown_filter(key))
    if negated and not predicate.negatable:
        raise QueryError(_("“%(key)s” cannot be negated.", key=predicate.key))
    parts = _split_outside_quotes(raw, ",".__eq__) if predicate.multiple else [raw]
    values = [part.replace('"', "") for part in parts]
    return negated, predicate, [value for value in values if value]


def _parse_sort(value: str) -> str:
    if value.removeprefix("-") not in SORT_COLUMNS:
        raise QueryError(
            _(
                "Cannot sort by “%(value)s”. Use one of %(keys)s.",
                value=value.removeprefix("-"),
                keys=", ".join(SORT_COLUMNS),
            )
        )
    return value


def _parse_limit(value: str) -> int:
    if not value.isdecimal() or int(value) == 0:
        raise QueryError(_("“%(value)s” is not a valid limit.", value=value))
    return int(value)


_RESULT_PARSERS = {"sort": _parse_sort, "limit": _parse_limit}


def _split_outside_quotes(text: str, is_separator: Callable[[str], bool]) -> list[str]:
    """Non-empty parts; the quotes are kept."""
    parts = [""]
    in_quotes = False
    for ch in text:
        if not in_quotes and is_separator(ch):
            parts.append("")
            continue
        if ch == '"':
            in_quotes = not in_quotes
        parts[-1] += ch
    return [part for part in parts if part]


def quote_value(value: str, multiple: bool = True) -> str:
    value = value.replace('"', "")
    if any(ch.isspace() for ch in value) or (multiple and "," in value):
        return f'"{value}"'
    return value
