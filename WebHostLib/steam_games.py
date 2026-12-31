import os

import yaml
import datetime

from pony.orm import Database, Json, Optional, PrimaryKey, Required, db_session

import Utils

_configpath = os.path.abspath("config.yaml")
if not os.path.exists(_configpath):
    _configpath = os.path.abspath(Utils.user_path("config.yaml"))

_config = {}
if os.path.exists(_configpath):
    with open(_configpath) as _f:
        _config = yaml.safe_load(_f) or {}

db = Database()

db.bind(
    provider="postgres",
    host="host.docker.internal",
    user=_config.get("PG_USER"),
    password=_config.get("PG_PASSWORD"),
    database="hetzner",
    connect_timeout=10,
    sslmode="require",
    options="-c search_path=gregipelago",
)


class SteamGame(db.Entity):

    _table_ = ("gregipelago", "steam_games")

    id = PrimaryKey(int, auto=True)
    game_name = Required(str, unique=True)
    steam_appid = Optional(int, index=True)
    platform = Required(str, default="steam")


class NewroomSend(db.Entity):

    _table_ = ("gregipelago", "roomdata")

    id = PrimaryKey(int, auto=True)
    roomid = Required(str)
    timestamp = Required(datetime.datetime, default=lambda: datetime.datetime.now(datetime.UTC))


class SteamPriceCache(db.Entity):

    _table_ = ("gregipelago", "steam_price_cache")

    steam_appid = PrimaryKey(int, auto=False)
    is_free = Required(bool, default=False)
    price_overview = Optional(Json)
    fetch_failed = Required(bool, default=False)
    # Deliberately naive (not timezone-aware) - the steam_price_cache
    # column is a plain TIMESTAMP (no time zone), so Postgres always
    # hands back naive datetimes on read regardless of what's written.
    # Staying naive throughout avoids a "can't compare offset-naive
    # and offset-aware datetimes" crash in steam_price_refresher.py.
    fetched_at = Required(datetime.datetime, default=lambda: datetime.datetime.utcnow())


db.generate_mapping(create_tables=False)


@db_session
def send_newroom(roomid):
    NewroomSend(roomid=roomid)