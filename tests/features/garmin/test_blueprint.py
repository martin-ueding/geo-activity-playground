import pytest
from garmin_personal_api import HttpError

from geo_activity_playground.features.garmin import blueprint
from geo_activity_playground.features.garmin.model import get_garmin_auth


def test_save_key_stores_it_after_obtaining_token(
    client, app, monkeypatch: pytest.MonkeyPatch
) -> None:
    keys: list[str] = []
    monkeypatch.setattr(
        blueprint, "obtain_bearer_token", lambda key, **_: keys.append(key)
    )

    response = client.post("/settings/garmin", data={"garmin_api_key": " key "})

    assert response.status_code == 302
    assert keys == ["key"]
    with app.app_context():
        assert get_garmin_auth().api_key == "key"
    assert b"Disconnect from Garmin Connect" in client.get("/settings/garmin").data

    client.post("/settings/garmin-disconnect")
    with app.app_context():
        assert get_garmin_auth().api_key is None


def test_rejected_key_is_not_stored(
    client, app, monkeypatch: pytest.MonkeyPatch
) -> None:
    def reject(key: str, **_) -> str:
        raise HttpError(status_code=400, method="POST", url="u", response_text="bad")

    monkeypatch.setattr(blueprint, "obtain_bearer_token", reject)

    client.post("/settings/garmin", data={"garmin_api_key": "bad"})

    with app.app_context():
        assert get_garmin_auth().api_key is None
