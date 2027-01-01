"""Backfill the source of activities from before sources were recorded.

Duplicate matching ignores activities without a source, so these never matched. Back
then only the directory, the Strava export, the Strava API and Hammerhead existed.
The Strava export was already recognized in `746b73795e2e`. Of the rest, only the
directory stored a path. Strava activity IDs are integers, so a remaining ID with
any other character is from Hammerhead. Activities without path and ID stay unknown.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "791daad93394"
down_revision: str | None = "da15c9f2d954"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        "UPDATE activities SET source = 'directory' "
        "WHERE source IS NULL AND path IS NOT NULL"
    )

    bind = op.get_bind()
    remote = bind.execute(
        sa.text(
            "SELECT id, upstream_id FROM activities "
            "WHERE source IS NULL AND path IS NULL AND upstream_id IS NOT NULL"
        )
    ).all()
    updates = [
        {"id": id, "source": "strava" if upstream_id.isdecimal() else "hammerhead"}
        for id, upstream_id in remote
    ]
    if updates:
        bind.execute(
            sa.text("UPDATE activities SET source = :source WHERE id = :id"), updates
        )


def downgrade() -> None:
    """The backfilled sources are correct for the previous revision as well."""
