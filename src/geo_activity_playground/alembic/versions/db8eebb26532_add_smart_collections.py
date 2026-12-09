import json
from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "db8eebb26532"
down_revision: str | None = "89b929984c63"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "smart_collections",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("query_json", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
        sa.UniqueConstraint("query_json"),
    )
    _turn_favorites_into_collections()

    with op.batch_alter_table("config_ui", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("explorer_collection_id", sa.Integer(), nullable=True)
        )
        batch_op.create_foreign_key(
            "config_ui_explorer_collection_id",
            "smart_collections",
            ["explorer_collection_id"],
            ["id"],
        )
    _turn_explorer_filter_into_collection()
    with op.batch_alter_table("config_ui", schema=None) as batch_op:
        batch_op.drop_column("explorer_filter_json")

    # The collections have the IDs of the queries that they come from.
    with op.batch_alter_table("heatmap_tile_cache", schema=None) as batch_op:
        batch_op.drop_index("ix_heatmap_tile_cache_search_query_id")
        batch_op.drop_index("idx_heatmap_tile_cache_lookup")
        batch_op.drop_constraint("uq_heatmap_tile_cache_tile_query", type_="unique")
        batch_op.drop_constraint("heatmap_cache_search_query_id", type_="foreignkey")
        batch_op.alter_column("search_query_id", new_column_name="collection_id")
    with op.batch_alter_table("heatmap_tile_cache", schema=None) as batch_op:
        batch_op.create_index(
            "idx_heatmap_tile_cache_lookup",
            ["zoom", "tile_x", "tile_y", "collection_id"],
        )
        batch_op.create_index("ix_heatmap_tile_cache_collection_id", ["collection_id"])
        batch_op.create_unique_constraint(
            "uq_heatmap_tile_cache_tile_query",
            ["zoom", "tile_x", "tile_y", "collection_id"],
        )
        batch_op.create_foreign_key(
            "heatmap_cache_collection_id",
            "smart_collections",
            ["collection_id"],
            ["id"],
        )

    with op.batch_alter_table("stored_search_queries", schema=None) as batch_op:
        batch_op.drop_column("is_favorite")


def _turn_favorites_into_collections() -> None:
    connection = op.get_bind()
    favorites = connection.execute(
        sa.text(
            "select id, query_json from stored_search_queries "
            "where is_favorite order by id"
        )
    ).all()
    for id, query_json in favorites:
        _add_collection(id, _describe(json.loads(query_json)), query_json)
    connection.execute(sa.text("delete from stored_search_queries where is_favorite"))
    connection.execute(
        sa.text(
            "delete from heatmap_tile_cache where search_query_id is not null "
            "and search_query_id not in (select id from smart_collections)"
        )
    )


def _turn_explorer_filter_into_collection() -> None:
    connection = op.get_bind()
    for config_id, filter_json in connection.execute(
        sa.text("select id, explorer_filter_json from config_ui")
    ).all():
        if not json.loads(filter_json).get("and"):
            continue
        select_id = sa.text("select id from smart_collections where query_json = :json")
        id = connection.scalar(select_id, {"json": filter_json})
        if id is None:
            _add_collection(None, "Explorer tiles", filter_json)
            id = connection.scalar(select_id, {"json": filter_json})
        connection.execute(
            sa.text("update config_ui set explorer_collection_id = :id where id = :c"),
            {"id": id, "c": config_id},
        )


def _add_collection(id: int | None, name: str, query_json: str) -> None:
    connection = op.get_bind()
    taken = connection.scalars(sa.text("select name from smart_collections")).all()
    if name in taken:
        name = f"{name} ({id})"
    connection.execute(
        sa.text(
            "insert into smart_collections (id, name, query_json) "
            "values (:id, :name, :json)"
        ),
        {"id": id, "name": name, "json": query_json},
    )


_NAMES = {
    "kind": "select name from kinds where id = :id",
    "equipment": "select name from equipments where id = :id",
    "tag": "select tag from tags where id = :id",
    "start": "select name from places where id = :id",
    "end": "select name from places where id = :id",
    "stop": "select name from places where id = :id",
    "segment": "select name from segments where id = :id",
}


def _describe(query: dict[str, Any]) -> str:
    """Initial name, similar to how the query is typed."""
    parts = []
    for entry in query["and"]:
        sign = "-" if "not" in entry else ""
        ((key, value),) = entry.get("not", entry).items()
        parts.append(f"{sign}{key}:{_describe_value(key, value)}")
    parts += [f"{key}:{query[key]}" for key in ["sort", "limit"] if key in query]
    return " ".join(parts)


def _describe_value(key: str, value: Any) -> str:
    match value:
        case list():
            return ",".join(_look_up(key, item) for item in value)
        case {"case": text}:
            return str(text)
        case dict() if key in ("date", "distance"):
            first = value.get("ge", value.get("gt", ""))
            last = value.get("lt", value.get("le", ""))
            return f"{first}..{last}"
        case dict():
            return ",".join(map(str, value.values()))
    return str(value)


def _look_up(key: str, item: Any) -> str:
    if key not in _NAMES:
        return str(item)
    name = op.get_bind().scalar(sa.text(_NAMES[key]), {"id": item})
    return f"#{item}" if name is None else name


def downgrade() -> None:
    raise NotImplementedError("The smart collections cannot be converted back.")
