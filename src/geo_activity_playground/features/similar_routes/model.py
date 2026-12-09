import datetime

import sqlalchemy as sa
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, aliased, mapped_column, relationship

from ...core.datamodel import DB, Activity

QUANTILES = ["p25", "p50", "p75", "p95", "p100", "mean"]
DEFAULT_QUANTILE = "p50"
DIRECTIONS = ["min", "max", "forward", "backward"]
DEFAULT_DIRECTION = "max"
DEFAULT_MAX_DISTANCE_M = 200.0


class RouteDistance(DB.Model):
    """Distances in meters from the points of an activity to a reference track.

    The quantiles are `None` when the tracks are too far apart to compare them
    in detail. The row then only records that the pair has been checked.
    """

    __tablename__ = "route_distances"

    activity_id: Mapped[int] = mapped_column(
        ForeignKey("activities.id", name="route_distance_activity_id"),
        primary_key=True,
    )
    activity: Mapped["Activity"] = relationship(
        foreign_keys=[activity_id], back_populates="route_distances"
    )

    reference_activity_id: Mapped[int] = mapped_column(
        ForeignKey("activities.id", name="route_distance_reference_activity_id"),
        primary_key=True,
        index=True,
    )
    reference_activity: Mapped["Activity"] = relationship(
        foreign_keys=[reference_activity_id],
        back_populates="reference_route_distances",
    )

    p25: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    p50: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    p75: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    p95: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    p100: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    mean: Mapped[float | None] = mapped_column(sa.Float, nullable=True)

    checked_at: Mapped[datetime.datetime] = mapped_column(
        sa.DateTime, nullable=False, default=datetime.datetime.now
    )


def select_similar_routes(
    activity_id: int,
    quantile: str = DEFAULT_QUANTILE,
    direction: str = DEFAULT_DIRECTION,
    max_distance_m: float = DEFAULT_MAX_DISTANCE_M,
) -> sa.Select:
    """Select ``activity_id`` and ``distance`` of the routes close to the given one."""
    forward = aliased(RouteDistance)
    backward = aliased(RouteDistance)
    match direction:
        case "forward":
            other_id = forward.reference_activity_id
            distance = getattr(forward, quantile)
            query = sa.select().where(forward.activity_id == activity_id)
        case "backward":
            other_id = backward.activity_id
            distance = getattr(backward, quantile)
            query = sa.select().where(backward.reference_activity_id == activity_id)
        case "min" | "max":
            other_id = forward.reference_activity_id
            combine = sa.func.min if direction == "min" else sa.func.max
            distance = combine(getattr(forward, quantile), getattr(backward, quantile))
            query = (
                sa.select()
                .select_from(forward)
                .join(
                    backward,
                    (backward.activity_id == forward.reference_activity_id)
                    & (backward.reference_activity_id == forward.activity_id),
                )
                .where(forward.activity_id == activity_id)
            )
        case _:
            raise ValueError(f"Unknown direction {direction!r}.")
    return query.add_columns(
        other_id.label("activity_id"), distance.label("distance")
    ).where(distance.is_not(None), distance <= max_distance_m)
