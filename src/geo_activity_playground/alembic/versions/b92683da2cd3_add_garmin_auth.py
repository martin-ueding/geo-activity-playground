"""Add Garmin auth."""

import json
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b92683da2cd3"
down_revision: str | None = "ce019074d46d"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "garmin_auth",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("api_key", sa.String(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    _update_priorities(lambda priorities: priorities.setdefault("garmin", 30))


def downgrade() -> None:
    _update_priorities(lambda priorities: priorities.pop("garmin", None))
    op.drop_table("garmin_auth")


def _update_priorities(change) -> None:
    bind = op.get_bind()
    for config_id, raw in bind.execute(
        sa.text("SELECT id, duplicate_source_priorities FROM config_activity_import")
    ).all():
        priorities = json.loads(raw) if isinstance(raw, str) else dict(raw)
        change(priorities)
        bind.execute(
            sa.text(
                "UPDATE config_activity_import SET duplicate_source_priorities = :p "
                "WHERE id = :id"
            ),
            {"p": json.dumps(priorities), "id": config_id},
        )
