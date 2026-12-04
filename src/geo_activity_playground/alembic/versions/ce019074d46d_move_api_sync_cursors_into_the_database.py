"""Move API sync cursors into the database.

The incremental sync position of every remote source moves into one table, so the
Hammerhead cursor moves out of `hammerhead_auth`.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "ce019074d46d"
down_revision: str | None = "8b48dc908cba"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "api_sync_cursors",
        sa.Column("source", sa.String(), nullable=False),
        sa.Column("value", sa.String(), nullable=False),
        sa.PrimaryKeyConstraint("source"),
    )
    op.execute(
        "INSERT INTO api_sync_cursors (source, value) "
        "SELECT 'hammerhead', SUBSTR(MAX(last_activity_date), 1, 10) "
        "FROM hammerhead_auth "
        "WHERE last_activity_date IS NOT NULL HAVING COUNT(*) > 0"
    )
    with op.batch_alter_table("hammerhead_auth", schema=None) as batch_op:
        batch_op.drop_column("last_activity_date")


def downgrade() -> None:
    with op.batch_alter_table("hammerhead_auth", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("last_activity_date", sa.VARCHAR(), nullable=True)
        )
    op.execute(
        "UPDATE hammerhead_auth SET last_activity_date = "
        "(SELECT value FROM api_sync_cursors WHERE source = 'hammerhead')"
    )
    op.drop_table("api_sync_cursors")
