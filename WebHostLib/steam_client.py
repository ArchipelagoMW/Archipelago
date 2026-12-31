"""
Plain Steam HTTP client - deliberately has ZERO Flask/Blueprint
dependency, so it can be imported by:

- WebHostLib/api/steam.py, inside the running Flask app (ownership
  checks at request time)
- WebHostLib/steam_price_refresher.py, running as its OWN separate
  process/container (price lookups, on its own schedule)

without the refresher needing to import anything that drags in Flask
app creation, Blueprints, or WebHostLib/models.py at all. That's the
whole point of this file existing separately from api/steam.py.
"""

import requests

STEAM_API_BASE = "https://api.steampowered.com"
STEAM_STORE_BASE = "https://store.steampowered.com"
STEAM_COUNTRY_CODE = "gb"


class SteamLookupError(Exception):
    """Raised for any Steam-side failure we want to surface to the caller.

    Carries the real HTTP status code when there is one (e.g. 429 for
    a rate limit), so callers can react differently to "rate limited"
    versus any other failure instead of treating them identically."""

    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.status_code = status_code


def steam_request(url, params=None):
    try:
        response = requests.get(
            url,
            params=params,
            timeout=20,
            headers={"User-Agent": "Archipelago-SupportedGames/1.0"},
        )
        response.raise_for_status()
        return response.json()
    except requests.HTTPError as e:
        status_code = e.response.status_code if e.response is not None else None
        raise SteamLookupError(f"Steam request failed: {e}", status_code=status_code)
    except requests.RequestException as e:
        raise SteamLookupError(f"Steam request failed: {e}")
    except ValueError:
        raise SteamLookupError("Steam returned an invalid JSON response.")


def fetch_app_price_info(appid):
    """Uncached, LIVE Steam Store lookup for a single AppID.

    Only ever called by the background refresher now - the web
    request path (api/steam.py's get_app_price_info()) reads
    Postgres instead and never calls this directly."""

    data = steam_request(
        f"{STEAM_STORE_BASE}/api/appdetails",
        params={"appids": appid, "cc": STEAM_COUNTRY_CODE, "l": "english"},
    )

    app_data = data.get(str(appid))
    if not app_data or not app_data.get("success"):
        return {"is_free": False, "price_overview": None}

    details = app_data.get("data", {})
    return {
        "is_free": bool(details.get("is_free")),
        "price_overview": details.get("price_overview"),
    }