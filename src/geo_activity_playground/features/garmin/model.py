import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from ...core.datamodel import DB


class GarminAuth(DB.Model):
    """Personal API key for the Garmin Connect Personal API.

    Single-row table.
    """

    __tablename__ = "garmin_auth"

    id: Mapped[int] = mapped_column(primary_key=True)
    api_key: Mapped[str | None] = mapped_column(sa.String, nullable=True)


def get_garmin_auth() -> GarminAuth:
    row = DB.session.scalar(sa.select(GarminAuth).limit(1))
    if row is None:
        row = GarminAuth()
        DB.session.add(row)
        DB.session.commit()
    return row
