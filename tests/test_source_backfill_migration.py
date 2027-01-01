import pathlib

import pytest
import sqlalchemy as sa
from alembic import command
from alembic.config import Config

REPO_ROOT = pathlib.Path(__file__).parent.parent
BEFORE = "da15c9f2d954"
BACKFILLED = "791daad93394"

ACTIVITIES = [
    # id, path, upstream_id, source, expected source
    (1, "Activities/ride.fit", "ab12" * 16, None, "directory"),
    (2, "Activities/old.gpx", None, None, "directory"),
    (3, None, "13579246801", None, "strava"),
    (4, None, "1234.activity.0f2e6c1a-9b7d", None, "hammerhead"),
    (5, None, None, None, None),
    (6, "Strava Export/activities/1.fit.gz", "1", "strava_export", "strava_export"),
    (7, None, "9876", "garmin", "garmin"),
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


def test_sources_are_backfilled(alembic_config: Config) -> None:
    engine = sa.create_engine(alembic_config.get_main_option("sqlalchemy.url"))
    command.upgrade(alembic_config, BEFORE)
    with engine.begin() as connection:
        for id, path, upstream_id, source, _ in ACTIVITIES:
            connection.execute(
                sa.text(
                    "INSERT INTO activities (id, path, upstream_id, source) "
                    "VALUES (:id, :path, :upstream_id, :source)"
                ),
                {"id": id, "path": path, "upstream_id": upstream_id, "source": source},
            )

    command.upgrade(alembic_config, BACKFILLED)

    with engine.connect() as connection:
        sources = dict(
            connection.execute(sa.text("SELECT id, source FROM activities"))
            .tuples()
            .all()
        )
    engine.dispose()
    assert sources == {id: expected for id, *_, expected in ACTIVITIES}
