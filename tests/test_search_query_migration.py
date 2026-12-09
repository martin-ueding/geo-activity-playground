import json
import pathlib

import pytest
import sqlalchemy as sa
from alembic import command
from alembic.config import Config

from geo_activity_playground.core.activity_query import ActivityQuery

REPO_ROOT = pathlib.Path(__file__).parent.parent
BEFORE = "f9a36e9619e3"
CONVERTED = "89b929984c63"
COLLECTIONS = "db8eebb26532"

OLD_QUERIES = [
    {"kind": [3, 1], "name": "Über", "tag": [1], "tag_exclude": [2]},
    {
        "distance_km_min": 10.0,
        "distance_km_max": 50,
        "start_begin": "2024-01-01",
        "start_end": "2024-03-01",
    },
    {"name": "A", "name_case_sensitive": True, "start_place": 4, "device": ["b", "a"]},
    {"start_end": "2024-03-01", "start_begin": "nonsense"},
    {"start_begin": "nonsense"},
    {"start_end": "2024-03-01"},
]


@pytest.fixture
def alembic_config(tmp_path: pathlib.Path) -> Config:
    config = Config(REPO_ROOT / "alembic.ini")
    config.set_main_option(
        "script_location", str(REPO_ROOT / "src/geo_activity_playground/alembic")
    )
    config.set_main_option(
        "sqlalchemy.url", f"sqlite:///{tmp_path / 'database.sqlite'}"
    )
    return config


@pytest.fixture
def engine(alembic_config: Config):
    engine = sa.create_engine(alembic_config.get_main_option("sqlalchemy.url"))
    yield engine
    engine.dispose()


@pytest.fixture
def migrated(alembic_config: Config, engine: sa.Engine) -> dict[int, str]:
    command.upgrade(alembic_config, BEFORE)
    with engine.begin() as connection:
        for i, query in enumerate(OLD_QUERIES):
            connection.execute(
                sa.text(
                    "insert into stored_search_queries (id, query_json, is_favorite, last_used) "
                    "values (:id, :query, :favorite, '2024-01-01 00:00:00')"
                ),
                {
                    "id": i,
                    "query": json.dumps(query, sort_keys=True),
                    "favorite": i == 5,
                },
            )
    command.upgrade(alembic_config, CONVERTED)
    return _rows(engine, "select id, query_json from stored_search_queries")


def _rows(engine: sa.Engine, query: str) -> dict:
    with engine.connect() as connection:
        return dict(connection.execute(sa.text(query)).tuples().all())


def test_migrated_queries_are_canonical(migrated: dict[int, str]) -> None:
    for query_json in migrated.values():
        assert ActivityQuery.from_json(query_json).to_json() == query_json


def test_migrated_queries(migrated: dict[int, str]) -> None:
    assert {id: json.loads(q)["and"] for id, q in migrated.items()} == {
        0: [{"name": "Über"}, {"kind": [1, 3]}, {"tag": [1]}, {"not": {"tag": [2]}}],
        1: [
            {"date": {"ge": "2024-01-01", "lt": "2024-03-01"}},
            {"distance": {"ge": 10.0, "le": 50.0}},
        ],
        2: [{"name": {"case": "A"}}, {"device": ["a", "b"]}, {"start": [4]}],
        # The favorite survives out of two queries that mean the same.
        5: [{"date": {"lt": "2024-03-01"}}],
    }


RIDES = json.dumps({"and": [{"kind": [1]}], "v": 1})
NOT_TAGGED = json.dumps(
    {"and": [{"date": {"lt": "2024-03-01"}}, {"not": {"tag": [1, 9]}}], "v": 1}
)
HISTORY = json.dumps({"and": [{"name": "x"}], "v": 1})


@pytest.mark.parametrize(
    "explorer_filter, explorer_collection",
    [("{}", None), (RIDES, "kind:Ride"), (HISTORY, "Explorer tiles")],
)
def test_favorites_become_collections(
    alembic_config: Config,
    engine: sa.Engine,
    explorer_filter: str,
    explorer_collection: str | None,
) -> None:
    command.upgrade(alembic_config, CONVERTED)
    with engine.begin() as connection:
        connection.execute(sa.text("insert into kinds (id, name) values (1, 'Ride')"))
        connection.execute(
            sa.text("insert into tags (id, tag, color) values (1, 'work', '')")
        )
        config = sa.Table("config_ui", sa.MetaData(), autoload_with=connection)
        connection.execute(
            config.insert().values(
                {column.name: sa.literal_column("0") for column in config.columns}
            )
        )
        connection.execute(
            sa.text("update config_ui set id = 1, explorer_filter_json = :filter"),
            {"filter": explorer_filter},
        )
        for id, query_json, favorite in [
            (3, RIDES, True),
            (4, NOT_TAGGED, True),
            (5, HISTORY, False),
        ]:
            connection.execute(
                sa.text(
                    "insert into stored_search_queries (id, query_json, is_favorite, last_used) "
                    "values (:id, :query, :favorite, '2024-01-01 00:00:00')"
                ),
                {"id": id, "query": query_json, "favorite": favorite},
            )
        for id, query_id in enumerate([None, 3, 5, 8]):
            connection.execute(
                sa.text(
                    "insert into heatmap_tile_cache "
                    "(id, zoom, tile_x, tile_y, search_query_id, counts, included_activity_ids, num_activities) "
                    "values (:id, 1, 1, 1, :query, x'00', '[]', 0)"
                ),
                {"id": id, "query": query_id},
            )
    command.upgrade(alembic_config, COLLECTIONS)

    collections = _rows(engine, "select id, name from smart_collections")
    assert {id: collections[id] for id in [3, 4]} == {
        3: "kind:Ride",
        4: "date:..2024-03-01 -tag:work,#9",
    }
    assert _rows(engine, "select id, query_json from stored_search_queries") == {
        5: HISTORY
    }
    assert _rows(engine, "select id, collection_id from heatmap_tile_cache") == {
        0: None,
        1: 3,
    }
    explorer = _rows(engine, "select id, explorer_collection_id from config_ui")[1]
    assert collections.get(explorer) == explorer_collection
