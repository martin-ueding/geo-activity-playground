import json
from collections.abc import Sequence
from typing import Any

import dateutil.parser
import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "89b929984c63"
down_revision: str | None = "f9a36e9619e3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    connection = op.get_bind()

    rows = connection.execute(
        sa.text(
            "select id, query_json from stored_search_queries "
            "order by is_favorite desc, last_used desc"
        )
    ).all()
    seen: set[str] = set()
    for id, query_json in rows:
        converted = _convert(json.loads(query_json))
        if converted is None or converted in seen:
            connection.execute(
                sa.text("delete from heatmap_tile_cache where search_query_id = :id"),
                {"id": id},
            )
            connection.execute(
                sa.text("delete from stored_search_queries where id = :id"),
                {"id": id},
            )
        else:
            seen.add(converted)
            connection.execute(
                sa.text(
                    "update stored_search_queries set query_json = :value where id = :id"
                ),
                {"id": id, "value": converted},
            )

    for id, filter_json in connection.execute(
        sa.text("select id, explorer_filter_json from config_ui")
    ).all():
        connection.execute(
            sa.text(
                "update config_ui set explorer_filter_json = :value where id = :id"
            ),
            {"id": id, "value": _convert(json.loads(filter_json)) or "{}"},
        )


def _convert(old: dict[str, Any]) -> str | None:
    """Turn the values of the former search form into the query format.

    The order of the entries has to match `ActivityQuery.to_json`, as the JSON is
    compared as text.
    """
    entries: list[dict[str, Any]] = []
    if name := old.get("name"):
        entries.append(
            {"name": {"case": name} if old.get("name_case_sensitive") else name}
        )
    dates = {
        bound: date
        for bound, key in [("ge", "start_begin"), ("lt", "start_end")]
        if (date := _iso_date(old.get(key)))
    }
    if dates:
        entries.append({"date": dates})
    for key in ["kind", "equipment", "device", "tag"]:
        if values := old.get(key):
            entries.append({key: sorted(set(values))})
    if values := old.get("tag_exclude"):
        entries.append({"not": {"tag": sorted(set(values))}})
    distances = {
        bound: float(old[key])
        for bound, key in [("ge", "distance_km_min"), ("le", "distance_km_max")]
        if old.get(key) is not None
    }
    if distances:
        entries.append({"distance": distances})
    for key in ["start", "end", "stop"]:
        if (place_id := old.get(f"{key}_place")) is not None:
            entries.append({key: [place_id]})
    if not entries:
        return None
    return json.dumps({"v": 1, "and": entries}, sort_keys=True, ensure_ascii=False)


def _iso_date(text: str | None) -> str | None:
    if not text:
        return None
    try:
        return dateutil.parser.parse(text).date().isoformat()
    except (ValueError, OverflowError):
        return None


def downgrade() -> None:
    raise NotImplementedError("The stored search queries cannot be converted back.")
