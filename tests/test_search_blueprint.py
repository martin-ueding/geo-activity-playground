import datetime

from geo_activity_playground.core.activity_query import ActivityQuery
from geo_activity_playground.core.datamodel import (
    DB,
    StoredSearchQuery,
)


def test_search_page_survives_deleted_equipment_and_tag(client, app):
    with app.app_context():
        DB.session.add(
            StoredSearchQuery(
                query_json=ActivityQuery.parse(
                    "equipment:#9999 tag:#9999 -tag:#9999"
                ).to_json(),
                last_used=datetime.datetime(2024, 1, 1),
            )
        )
        DB.session.commit()

    response = client.get("/search/")
    assert response.status_code == 200
    assert "equipment:#9999 tag:#9999 -tag:#9999" in response.text
