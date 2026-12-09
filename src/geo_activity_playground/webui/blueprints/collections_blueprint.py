import sqlalchemy as sa
from flask import Blueprint, redirect, render_template, request, url_for
from flask.typing import ResponseReturnValue
from flask_babel import gettext as _

from ...core.activity_query import ActivityQuery
from ...core.config import ConfigAccessor
from ...core.datamodel import DB, SmartCollection
from ...core.stored_queries import find_collection, forget_query, get_collections
from ...features.explorer.clustering import rebuild_explorer_state
from ...features.heatmap.cache import delete_heatmap_cache_for_collection
from ..authenticator import Authenticator, needs_authentication
from ..flasher import Flasher, FlashTypes
from ..search_context import query_bar_context, query_string


def make_collections_blueprint(
    config_accessor: ConfigAccessor, authenticator: Authenticator, flasher: Flasher
) -> Blueprint:
    blueprint = Blueprint("collections", __name__, template_folder="templates")

    @blueprint.route("/")
    def index() -> ResponseReturnValue:
        return render_template(
            "collections/index.html.j2",
            collections=[
                (collection, str(query), len(query.activities()))
                for collection in get_collections()
                for query in [collection.activity_query]
            ],
            explorer_collection_id=config_accessor.ui().explorer_collection_id,
        )

    @blueprint.route("/save", methods=["POST"])
    @needs_authentication(authenticator)
    def save() -> ResponseReturnValue:
        name = request.form["name"].strip()
        query = ActivityQuery.parse(request.form["q"])
        if problem := _problem(name, query):
            flasher.flash_message(problem, FlashTypes.DANGER)
        else:
            DB.session.add(SmartCollection(name=name, query_json=query.to_json()))
            forget_query(query)
            DB.session.commit()
            flasher.flash_message(
                _("Saved the smart collection “%(name)s”.", name=name),
                FlashTypes.SUCCESS,
            )
        text = request.form["q"] if query.errors else str(query)
        return redirect(f"{request.args['redirect']}?{query_string(text)}")

    @blueprint.route("/<int:id>/edit", methods=["GET", "POST"])
    @needs_authentication(authenticator)
    def edit(id: int) -> ResponseReturnValue:
        collection = DB.get_or_404(SmartCollection, id)
        name = collection.name
        query = collection.activity_query
        text = str(query)
        if request.method == "POST":
            name = request.form["name"].strip()
            text = request.form["q"]
            query = ActivityQuery.parse(text)
            problem = _problem(name, query, collection)
            if problem is None:
                _update(collection, name, query)
                return redirect(url_for(".index"))
            if not query.errors:
                flasher.flash_message(problem, FlashTypes.DANGER)
        return render_template(
            "collections/edit.html.j2",
            collection=collection,
            name=name,
            **query_bar_context(query, text),
        )

    def _update(collection: SmartCollection, name: str, query: ActivityQuery) -> None:
        collection.name = name
        query_changed = collection.query_json != query.to_json()
        if query_changed:
            collection.query_json = query.to_json()
            forget_query(query)
        DB.session.commit()
        if query_changed:
            delete_heatmap_cache_for_collection(collection.id)
            ui_config = config_accessor.ui()
            if ui_config.explorer_collection_id == collection.id:
                rebuild_explorer_state(ui_config.explorer_zoom_levels)
        flasher.flash_message(
            _("Saved the smart collection “%(name)s”.", name=name), FlashTypes.SUCCESS
        )

    @blueprint.route("/<int:id>/delete", methods=["POST"])
    @needs_authentication(authenticator)
    def delete(id: int) -> ResponseReturnValue:
        collection = DB.get_or_404(SmartCollection, id)
        if config_accessor.ui().explorer_collection_id == id:
            flasher.flash_message(
                _(
                    "“%(name)s” selects the activities that count for explorer tiles. Choose others in the settings before deleting it.",
                    name=collection.name,
                ),
                FlashTypes.DANGER,
            )
        else:
            delete_heatmap_cache_for_collection(id)
            DB.session.delete(collection)
            DB.session.commit()
            flasher.flash_message(
                _("Deleted the smart collection “%(name)s”.", name=collection.name),
                FlashTypes.SUCCESS,
            )
        return redirect(url_for(".index"))

    return blueprint


def _problem(
    name: str, query: ActivityQuery, collection: SmartCollection | None = None
) -> str | None:
    """Why the collection cannot have this name and query."""
    if query.errors:
        return " ".join(query.errors)
    if not name:
        return _("A smart collection needs a name.")
    if not query:
        return _("A smart collection needs at least one filter.")
    same_name = DB.session.scalar(
        sa.select(SmartCollection).where(SmartCollection.name == name)
    )
    if same_name not in (None, collection):
        return _("There already is a smart collection “%(name)s”.", name=name)
    same_query = find_collection(query)
    if same_query not in (None, collection):
        assert same_query
        return _(
            "The smart collection “%(name)s” already has this filter.",
            name=same_query.name,
        )
    return None
