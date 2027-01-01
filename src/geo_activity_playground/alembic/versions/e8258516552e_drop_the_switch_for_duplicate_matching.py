"""Drop the switch for duplicate matching.

Matching only records candidates unless auto-resolve is on, so it always runs now.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e8258516552e"
down_revision: str | None = "791daad93394"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("config_activity_import", schema=None) as batch_op:
        batch_op.drop_column("duplicate_matching_enabled")


def downgrade() -> None:
    with op.batch_alter_table("config_activity_import", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "duplicate_matching_enabled",
                sa.Boolean(),
                server_default=sa.true(),
                nullable=False,
            )
        )
