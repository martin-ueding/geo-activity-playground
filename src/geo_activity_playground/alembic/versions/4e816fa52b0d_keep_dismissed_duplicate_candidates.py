from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "4e816fa52b0d"
down_revision: str | None = "5962a07812a3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("duplicate_candidates", schema=None) as batch_op:
        batch_op.add_column(sa.Column("dismissed_at", sa.DateTime(), nullable=True))


def downgrade() -> None:
    op.execute("DELETE FROM duplicate_candidates WHERE dismissed_at IS NOT NULL")
    with op.batch_alter_table("duplicate_candidates", schema=None) as batch_op:
        batch_op.drop_column("dismissed_at")
