import dataclasses
import datetime
from collections.abc import Callable, Iterable

import sqlalchemy as sa
from flask_babel import gettext

from ..features.places.model import Place, Stay, StayKind
from ..features.segments.model import Segment, SegmentMatch
from .datamodel import (
    DB,
    Activity,
    Equipment,
    Kind,
    Tag,
    activity_tag_association_table,
)

MAX_SUGGESTIONS = 20


@dataclasses.dataclass(frozen=True)
class Suggestion:
    value: str
    label: str
    count: int | None = None


type Suggester = Callable[[str], list[Suggestion]]


def no_suggestions(prefix: str) -> list[Suggestion]:
    return []


def _matching(rows: Iterable[tuple[str | None, int]], prefix: str) -> list[Suggestion]:
    needle = prefix.casefold()
    return [
        Suggestion(value=name, label=name, count=count)
        for name, count in rows
        if name and needle in name.casefold()
    ][:MAX_SUGGESTIONS]


def _activity_count() -> sa.Label:
    return sa.func.count(sa.distinct(Activity.id)).label("count")


def suggest_kinds(prefix: str) -> list[Suggestion]:
    return _matching(
        DB.session.execute(
            sa.select(Kind.name, _activity_count())
            .outerjoin(Activity, Activity.kind_id == Kind.id)
            .group_by(Kind.id)
            .order_by(sa.desc("count"), Kind.name)
        ).tuples(),
        prefix,
    )


def suggest_equipment(prefix: str) -> list[Suggestion]:
    return _matching(
        DB.session.execute(
            sa.select(Equipment.name, _activity_count())
            .outerjoin(Activity, Activity.equipment_id == Equipment.id)
            .group_by(Equipment.id)
            .order_by(sa.desc("count"), Equipment.name)
        ).tuples(),
        prefix,
    )


def suggest_devices(prefix: str) -> list[Suggestion]:
    return _matching(
        DB.session.execute(
            sa.select(Activity.device_from_file, _activity_count())
            .where(Activity.device_from_file.is_not(None))
            .group_by(Activity.device_from_file)
            .order_by(sa.desc("count"), Activity.device_from_file)
        ).tuples(),
        prefix,
    )


def suggest_tags(prefix: str) -> list[Suggestion]:
    return _matching(
        DB.session.execute(
            sa.select(
                Tag.tag,
                sa.func.count(activity_tag_association_table.c.left_id).label("count"),
            )
            .outerjoin(
                activity_tag_association_table,
                activity_tag_association_table.c.right_id == Tag.id,
            )
            .group_by(Tag.id)
            .order_by(sa.desc("count"), Tag.tag)
        ).tuples(),
        prefix,
    )


def suggest_names(prefix: str) -> list[Suggestion]:
    return _matching(
        DB.session.execute(
            sa.select(Activity.name, _activity_count())
            .where(Activity.name.icontains(prefix, autoescape=True))
            .group_by(Activity.name)
            .order_by(sa.desc("count"), Activity.name)
            .limit(MAX_SUGGESTIONS)
        ).tuples(),
        prefix,
    )


def suggest_dates(prefix: str) -> list[Suggestion]:
    year = sa.extract("year", Activity.start)
    if len(prefix) >= 4 and prefix[:4].isdigit():
        month = sa.extract("month", Activity.start)
        rows = DB.session.execute(
            sa.select(month, _activity_count())
            .where(year == int(prefix[:4]))
            .group_by(month)
            .order_by(month)
        ).tuples()
        months = [
            Suggestion(
                value=f"{prefix[:4]}-{m:02d}", label=f"{prefix[:4]}-{m:02d}", count=c
            )
            for m, c in rows
            if m is not None
        ]
        return [s for s in months if s.value.startswith(prefix)] or months
    rows = DB.session.execute(
        sa.select(year, _activity_count())
        .where(Activity.start.is_not(None))
        .group_by(year)
        .order_by(year.desc())
    ).tuples()
    years = [Suggestion(value=str(y), label=str(y), count=c) for y, c in rows]
    today = datetime.date.today()
    ranges = [
        Suggestion(
            value=f"{today.year}-01-01..",
            label=gettext("Since the beginning of this year"),
        ),
    ]
    return [s for s in years + ranges if s.value.startswith(prefix)]


def suggest_distances(prefix: str) -> list[Suggestion]:
    return [
        s
        for s in [
            Suggestion(">50", gettext("More than %(n)d km", n=50)),
            Suggestion(">100", gettext("More than %(n)d km", n=100)),
            Suggestion("<10", gettext("Less than %(n)d km", n=10)),
            Suggestion("20..50", gettext("Between %(a)d and %(b)d km", a=20, b=50)),
        ]
        if s.value.startswith(prefix)
    ]


def place_suggester(kind: StayKind | None) -> Suggester:
    def suggest(prefix: str) -> list[Suggestion]:
        join_condition = Stay.place_id == Place.id
        if kind is not None:
            join_condition &= Stay.kind == kind
        return _matching(
            DB.session.execute(
                sa.select(
                    Place.name,
                    sa.func.count(sa.distinct(Stay.activity_id)).label("count"),
                )
                .outerjoin(Stay, join_condition)
                .group_by(Place.id)
                .order_by(sa.desc("count"), Place.name)
            ).tuples(),
            prefix,
        )

    return suggest


def suggest_segments(prefix: str) -> list[Suggestion]:
    return _matching(
        DB.session.execute(
            sa.select(
                Segment.name,
                sa.func.count(sa.distinct(SegmentMatch.activity_id)).label("count"),
            )
            .outerjoin(SegmentMatch, SegmentMatch.segment_id == Segment.id)
            .group_by(Segment.id)
            .order_by(sa.desc("count"), Segment.name)
        ).tuples(),
        prefix,
    )


def suggest_sort(prefix: str) -> list[Suggestion]:
    return [
        s
        for s in [
            Suggestion("-date", gettext("Newest first")),
            Suggestion("date", gettext("Oldest first")),
            Suggestion("-distance", gettext("Longest first")),
            Suggestion("distance", gettext("Shortest first")),
            Suggestion("-duration", gettext("Longest duration first")),
            Suggestion("-ascent", gettext("Most elevation gain first")),
        ]
        if s.value.startswith(prefix)
    ]


def suggest_limit(prefix: str) -> list[Suggestion]:
    return [
        Suggestion(str(n), str(n)) for n in [10, 25, 100] if str(n).startswith(prefix)
    ]
