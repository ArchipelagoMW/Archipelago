from urllib.parse import urlparse
import re

from flask import current_app, jsonify, request
from pony.orm import db_session, select

from . import api_endpoints
from ..steam_games import SteamGame, SteamPriceCache  # note: this is your Postgres db, not WebHostLib/models.py's
from ..steam_client import STEAM_API_BASE, STEAM_STORE_BASE, SteamLookupError, steam_request


def resolve_user_id(user_id, api_key):

    user_id = str(user_id).strip()

    if re.fullmatch(r"\d{17}", user_id):
        return user_id

    if user_id.startswith("http://") or user_id.startswith("https://"):
        parsed = urlparse(user_id)

        profile_match = re.match(r"^/profiles/(\d{17})/?$", parsed.path)
        if profile_match:
            return profile_match.group(1)

        vanity_match = re.match(r"^/id/([^/]+)/?$", parsed.path)
        if vanity_match:
            user_id = vanity_match.group(1)

    vanity = user_id.strip("/")

    data = steam_request(
        f"{STEAM_API_BASE}/ISteamUser/ResolveVanityURL/v1/",
        params={"key": api_key, "vanityurl": vanity, "url_type": 1},
    )

    response = data.get("response", {})

    if response.get("success") != 1 or not response.get("steamid"):
        raise SteamLookupError("Profile not found, check your profile is public")

    return response["steamid"]


def get_owned_app_ids(steam_id, wanted_appids, api_key):

    data = steam_request(
        f"{STEAM_API_BASE}/IPlayerService/GetOwnedGames/v1/",
        params={
            "key": api_key,
            "steamid": steam_id,
            "include_appinfo": 1,
            "include_played_free_games": 1,
            "include_free_sub": 1,
        },
    )

    games = data.get("response", {}).get("games", [])
    owned_ids = {int(g["appid"]) for g in games if "appid" in g}

    return owned_ids & set(wanted_appids)


@db_session
def get_app_price_info(appid):

    row = SteamPriceCache.get(steam_appid=appid)
    if row is None:
        return {"is_free": False, "price_overview": None, "pending": True}

    return {
        "is_free": row.is_free,
        "price_overview": row.price_overview,
        "fetch_failed": row.fetch_failed,
    }


def format_price_and_sort_value(price_info):

    if price_info.get("pending"):
        return "Price pending (checking shortly)", None

    if price_info.get("fetch_failed"):
        return "Price unavailable (Steam is rate-limiting us, try again shortly)", None

    if price_info.get("is_free"):
        return "£0.00", 0.0

    price = price_info.get("price_overview")
    if not price:
        return "Price unavailable", None

    if price.get("currency") != "GBP":
        currency = price.get("currency") or "unknown currency"
        return f"Price unavailable (Steam returned {currency})", None

    final_price = price.get("final")
    if final_price is None:
        return "Price unavailable", None

    pounds = final_price / 100
    display = f"£{pounds:,.2f}"

    discount = price.get("discount_percent", 0)
    if discount and discount > 0:
        display += f" (SALE! -{discount}%)"

    return display, pounds


def steam_store_url(appid):
    return f"{STEAM_STORE_BASE}/app/{appid}/"


@db_session
def get_game_records():
    return {
        row.game_name: {"platform": row.platform, "steam_appid": row.steam_appid}
        for row in select(g for g in SteamGame)
    }


@api_endpoints.route("/steam_ownership", methods=["POST"])
def steam_ownership():
    api_key = current_app.config.get("STEAM_API_KEY")
    if not api_key:
        return jsonify(success=False, error="Steam integration is not configured on this server."), 500

    body = request.get_json(silent=True) or {}
    user = (body.get("user") or "").strip()

    if not user:
        return jsonify(success=False, error="No Steam UserID or vanity name provided."), 400

    game_records = get_game_records()

    # Only 'steam' platform rows ever need a live Steam call -
    # emulator/native/other rows are resolved from the DB alone.
    unique_appids = {
        record["steam_appid"]
        for record in game_records.values()
        if record["platform"] == "steam" and record["steam_appid"] is not None
    }

    try:
        steam_id = resolve_user_id(user, api_key)
        owned_appids = get_owned_app_ids(steam_id, unique_appids, api_key)
    except SteamLookupError as e:
        return jsonify(success=False, error=str(e)), 200

    results = {}

    for game_name, record in game_records.items():
        platform = (record["platform"] or "").strip().lower()

        if platform == "emulator":
            results[game_name] = {"status": "emulator"}
            continue

        if platform == "other":
            # itch.io / GOG / Battle.net / etc - can't verify ownership
            results[game_name] = {"status": "other"}
            continue

        if platform == "native":
            # Free AP-community download (e.g. APdoku) - anyone can
            # grab it, but it gets its own group/icon rather than
            # being merged into "owned".
            results[game_name] = {"status": "native"}
            continue

        # platform == "steam"
        appid = record["steam_appid"]

        if appid is None:
            # Data issue: marked as a Steam game but no AppID set.
            # Don't crash the whole request over one bad row - show
            # it as unavailable so it's still visible (and obviously
            # wrong) rather than taking down everyone else's results.
            results[game_name] = {
                "status": "not_owned",
                "price": "Price unavailable (no Steam AppID set)",
                "sortPrice": None,
                "url": None,
            }
            continue

        if appid in owned_appids:
            results[game_name] = {"status": "owned"}
            continue

        # Free-to-play games don't generate a normal ownership
        # record - anyone can install and play them, so treat them
        # as owned rather than showing a price for something free.
        price_info = get_app_price_info(appid)
        if price_info.get("is_free"):
            results[game_name] = {"status": "owned"}
            continue

        display_price, sort_price = format_price_and_sort_value(price_info)
        results[game_name] = {
            "status": "not_owned",
            "price": display_price,
            "sortPrice": sort_price,
            "url": steam_store_url(appid),
        }

    return jsonify(success=True, games=results)