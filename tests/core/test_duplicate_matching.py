import datetime

import sqlalchemy

from geo_activity_playground.core import duplicate_matching
from geo_activity_playground.core.config import ConfigAccessor
from geo_activity_playground.core.datamodel import (
    DB,
    Activity,
    DuplicateCandidate,
    get_or_make_equipment,
    get_or_make_kind,
    get_or_make_tag,
)
from geo_activity_playground.core.duplicate_matching import (
    DuplicateOutcome,
    check_for_duplicate,
    find_duplicate_candidate,
    merge_duplicate,
    pick_winner,
    scan_for_duplicates,
)
from geo_activity_playground.core.import_exclusion import ImportExclusion

START = datetime.datetime(2026, 1, 1, 10, 0, 0)


def _activity(**kwargs) -> Activity:
    defaults = {
        "name": "Ride",
        "start": START,
        "distance_km": 20.0,
        "elapsed_time": datetime.timedelta(hours=1),
    }
    defaults.update(kwargs)
    activity = Activity(**defaults)
    DB.session.add(activity)
    DB.session.commit()
    return activity


def test_find_duplicate_candidate_matches_within_tolerance(app_context) -> None:
    config = ConfigAccessor().activity_import()
    a = _activity(source="directory", upstream_id="hash-a")
    b = _activity(
        source="strava",
        upstream_id="123",
        start=START + datetime.timedelta(minutes=2),
    )

    assert find_duplicate_candidate(a, config) is b


def test_find_duplicate_candidate_ignores_far_apart_activities(app_context) -> None:
    config = ConfigAccessor().activity_import()
    a = _activity(source="directory", upstream_id="hash-a")
    _activity(
        source="strava",
        upstream_id="123",
        start=START + datetime.timedelta(minutes=30),
    )

    assert find_duplicate_candidate(a, config) is None


def test_find_duplicate_candidate_ignores_dissimilar_distance(app_context) -> None:
    config = ConfigAccessor().activity_import()
    a = _activity(source="directory", upstream_id="hash-a", distance_km=20.0)
    _activity(
        source="strava",
        upstream_id="123",
        start=START + datetime.timedelta(minutes=1),
        distance_km=40.0,
    )

    assert find_duplicate_candidate(a, config) is None


def test_find_duplicate_candidate_ignores_same_source(app_context) -> None:
    config = ConfigAccessor().activity_import()
    a = _activity(source="directory", upstream_id="hash-a")
    _activity(
        source="directory",
        upstream_id="hash-b",
        start=START + datetime.timedelta(minutes=1),
    )

    assert find_duplicate_candidate(a, config) is None


def test_pick_winner_uses_priority(app_context) -> None:
    config = ConfigAccessor().activity_import()
    directory_activity = _activity(source="directory", upstream_id="hash-a")
    strava_activity = _activity(
        source="strava",
        upstream_id="123",
        start=START + datetime.timedelta(minutes=1),
    )

    # Default priorities: directory=10, strava=20 -> directory wins.
    assert (
        pick_winner(directory_activity, strava_activity, config) is directory_activity
    )

    config.duplicate_source_priorities["strava"] = 5
    assert pick_winner(directory_activity, strava_activity, config) is strava_activity


def test_pick_winner_returns_none_on_tie(app_context) -> None:
    config = ConfigAccessor().activity_import()
    config.duplicate_source_priorities["strava"] = config.duplicate_source_priorities[
        "directory"
    ]
    a = _activity(source="directory", upstream_id="hash-a")
    b = _activity(
        source="strava",
        upstream_id="123",
        start=START + datetime.timedelta(minutes=1),
    )

    assert pick_winner(a, b, config) is None


def test_merge_duplicate_transfers_associations_and_deletes_loser(app_context) -> None:
    loser = _activity(source="directory", upstream_id="hash-a")
    loser.equipment = get_or_make_equipment("Bike")
    loser.kind = get_or_make_kind("Cycling")
    loser.tags = [get_or_make_tag("commute")]
    DB.session.commit()

    winner = _activity(
        source="strava",
        upstream_id="123",
        start=START + datetime.timedelta(minutes=1),
        name="Enriched name",
    )

    loser_id = loser.id
    merge_duplicate(winner, loser)

    assert DB.session.get(Activity, loser_id) is None
    assert winner.equipment is not None and winner.equipment.name == "Bike"
    assert winner.kind is not None and winner.kind.name == "Cycling"
    assert [tag.tag for tag in winner.tags] == ["commute"]

    exclusion = DB.session.scalar(sqlalchemy.select(ImportExclusion))
    assert exclusion is not None
    assert exclusion.source == "directory"
    assert exclusion.upstream_id == "hash-a"
    assert exclusion.reason == "merged_duplicate"


def test_check_for_duplicate_flags_candidate_by_default(app_context) -> None:
    config = ConfigAccessor().activity_import()
    # `a` stands in for an activity imported in an earlier scan; the hook only
    # ever runs once per activity, right after it is freshly imported.
    a = _activity(source="directory", upstream_id="hash-a")
    b = _activity(
        source="strava",
        upstream_id="123",
        start=START + datetime.timedelta(minutes=1),
    )

    check_for_duplicate(b, config)

    candidates = DB.session.scalars(sqlalchemy.select(DuplicateCandidate)).all()
    assert len(candidates) == 1
    assert DB.session.get(Activity, a.id) is not None
    assert DB.session.get(Activity, b.id) is not None


def test_check_for_duplicate_auto_resolves_when_enabled(app_context) -> None:
    config = ConfigAccessor().activity_import()
    config.duplicate_matching_auto_resolve = True
    a = _activity(source="directory", upstream_id="hash-a")
    b = _activity(
        source="strava",
        upstream_id="123",
        start=START + datetime.timedelta(minutes=1),
    )
    a_id, b_id = a.id, b.id

    check_for_duplicate(b, config)

    assert DB.session.scalars(sqlalchemy.select(DuplicateCandidate)).all() == []
    # directory outranks strava by default, so it survives.
    assert DB.session.get(Activity, a_id) is not None
    assert DB.session.get(Activity, b_id) is None


def _pair() -> tuple[Activity, Activity]:
    a = _activity(source="directory", upstream_id="hash-a")
    b = _activity(
        source="strava",
        upstream_id="123",
        start=START + datetime.timedelta(minutes=1),
    )
    return a, b


def test_scan_flags_each_pair_once(app_context) -> None:
    config = ConfigAccessor().activity_import()
    _pair()

    outcomes = scan_for_duplicates(config)

    assert outcomes[DuplicateOutcome.FLAGGED] == 1
    assert len(DB.session.scalars(sqlalchemy.select(DuplicateCandidate)).all()) == 1
    assert scan_for_duplicates(config)[DuplicateOutcome.FLAGGED] == 0


def test_scan_skips_dismissed_pairs(app_context) -> None:
    config = ConfigAccessor().activity_import()
    a, b = _pair()
    config.duplicate_matching_auto_resolve = True
    DB.session.add(
        DuplicateCandidate(
            activity_a_id=a.id,
            activity_b_id=b.id,
            detected_at=START,
            dismissed_at=START,
        )
    )
    DB.session.commit()

    outcomes = scan_for_duplicates(config)

    assert outcomes[DuplicateOutcome.FLAGGED] == outcomes[DuplicateOutcome.MERGED] == 0
    assert DB.session.get(Activity, a.id) is not None
    assert DB.session.get(Activity, b.id) is not None


def test_scan_merges_with_auto_resolve(app_context) -> None:
    config = ConfigAccessor().activity_import()
    config.duplicate_matching_auto_resolve = True
    a, b = _pair()
    a_id, b_id = a.id, b.id

    outcomes = scan_for_duplicates(config)

    assert outcomes[DuplicateOutcome.MERGED] == 1
    assert DB.session.get(Activity, a_id) is not None
    assert DB.session.get(Activity, b_id) is None


def test_scan_route_flags_pairs(client, app) -> None:
    with app.app_context():
        _pair()

    response = client.post("/settings/duplicate-matching/scan")

    assert response.status_code == 302
    with app.app_context():
        assert DB.session.scalars(sqlalchemy.select(DuplicateCandidate)).all()


def test_dismissed_pairs_are_hidden(client, app) -> None:
    with app.app_context():
        a, b = _pair()
        candidate = DuplicateCandidate(
            activity_a_id=a.id, activity_b_id=b.id, detected_at=START
        )
        DB.session.add(candidate)
        DB.session.commit()
        candidate_id = candidate.id

    client.post(f"/settings/possible-duplicates/dismiss/{candidate_id}")

    with app.app_context():
        assert DB.session.get_one(DuplicateCandidate, candidate_id).dismissed_at
    response = client.get("/settings/possible-duplicates")
    assert f"/dismiss/{candidate_id}" not in response.text


def test_scan_updates_the_tile_state_once(app_context, monkeypatch) -> None:
    config = ConfigAccessor().activity_import()
    config.duplicate_matching_auto_resolve = True
    _, b = _pair()
    later = START + datetime.timedelta(days=1)
    _activity(source="directory", upstream_id="hash-c", start=later)
    d = _activity(source="strava", upstream_id="456", start=later)
    losers = {b.id, d.id}
    calls = []
    monkeypatch.setattr(
        duplicate_matching, "remove_activities_from_tile_state", calls.append
    )

    assert scan_for_duplicates(config)[DuplicateOutcome.MERGED] == 2
    assert calls == [losers]
