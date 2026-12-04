import requests
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_babel import gettext as _
from garmin_personal_api import GarminPersonalApiError

from ...core.api_import import ApiAuthError, RateLimited
from ...core.datamodel import DB
from ...webui.authenticator import Authenticator, needs_authentication
from .importer import forget_bearer_token, obtain_bearer_token
from .model import get_garmin_auth


def register_garmin_settings(
    blueprint: Blueprint, authenticator: Authenticator
) -> None:
    @blueprint.route("/garmin", methods=["GET", "POST"])
    @needs_authentication(authenticator)
    def garmin():
        auth = get_garmin_auth()
        if request.method == "POST":
            api_key = request.form["garmin_api_key"].strip()
            forget_bearer_token()
            try:
                obtain_bearer_token(api_key, force_refresh=True)
            except (
                ApiAuthError,
                RateLimited,
                GarminPersonalApiError,
                requests.RequestException,
            ) as e:
                flash(
                    _("Could not connect to Garmin Connect: %(error)s", error=str(e)),
                    category="danger",
                )
                return redirect(url_for(".garmin"))
            auth.api_key = api_key
            DB.session.commit()
            flash(_("Connected to Garmin Connect"), category="success")
            return redirect(url_for(".garmin"))
        return render_template(
            "settings/garmin.html.j2", garmin_connected=bool(auth.api_key)
        )

    @blueprint.route("/garmin-disconnect", methods=["POST"])
    @needs_authentication(authenticator)
    def garmin_disconnect():
        get_garmin_auth().api_key = None
        DB.session.commit()
        forget_bearer_token()
        flash(_("Disconnected from Garmin Connect"), category="success")
        return redirect(url_for(".garmin"))
