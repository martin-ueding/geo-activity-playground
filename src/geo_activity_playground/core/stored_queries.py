import datetime

import sqlalchemy as sa

from .activity_query import ActivityQuery
from .datamodel import DB, SmartCollection, StoredSearchQuery


def find_collection(query: ActivityQuery) -> SmartCollection | None:
    return DB.session.scalar(
        sa.select(SmartCollection).where(SmartCollection.query_json == query.to_json())
    )


def get_collections() -> list[SmartCollection]:
    return sorted(
        DB.session.scalars(sa.select(SmartCollection)),
        key=lambda collection: collection.name.casefold(),
    )


def register_query(query: ActivityQuery) -> None:
    """Remember the query as used just now, unless it is kept as a collection."""
    if not query or query.errors or find_collection(query):
        return
    query_json = query.to_json()
    stored = DB.session.scalar(
        sa.select(StoredSearchQuery).where(StoredSearchQuery.query_json == query_json)
    )
    if stored is None:
        stored = StoredSearchQuery(query_json=query_json)
        DB.session.add(stored)
    stored.last_used = datetime.datetime.now()
    DB.session.commit()


def forget_query(query: ActivityQuery) -> None:
    DB.session.execute(
        sa.delete(StoredSearchQuery).where(
            StoredSearchQuery.query_json == query.to_json()
        )
    )


def get_recent_queries(limit: int = 10) -> list[StoredSearchQuery]:
    return list(
        DB.session.scalars(
            sa.select(StoredSearchQuery)
            .order_by(StoredSearchQuery.last_used.desc())
            .limit(limit)
        )
    )
