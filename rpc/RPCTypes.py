# Intentionally does not import anything from Archipelago. Clients will be able
# import this file as a standalone.

from dataclasses import dataclass
from enum import StrEnum
from typing import Optional


@dataclass
class Item:
    name: str
    location: str
    sent_by: str


@dataclass
class Inventory:
    game: str
    start_inventory: list[Item]
    received_items: list[Item]


@dataclass
class Player:
    slot: int
    name: str
    game: str
    finished: bool


@dataclass
class ServerInfo:
    port: int
    # the join password, not the admin `server_password`.
    password: Optional[str]


# Member names match `NetUtils.HintStatus`, values are what the client displays.
class HintStatus(StrEnum):
    HINT_UNSPECIFIED = "Unspecified"
    HINT_NO_PRIORITY = "No Priority"
    HINT_AVOID = "Avoid"
    HINT_PRIORITY = "Priority"
    HINT_FOUND = "Found"


class ItemClass(StrEnum):
    PROGRESSION = "progression"
    USEFUL = "useful"
    TRAP = "trap"


@dataclass
class Hint:
    receiving_player: str
    item: str
    # Empty for a normal item.
    item_classes: list[ItemClass]
    finding_player: str
    location: str
    # `None` is a vanilla entrance.
    entrance: Optional[str]
    status: HintStatus


@dataclass
class Hints:
    hints: list[Hint]
    points: int
    # Points needed for a new hint, 0 if hints are free.
    cost: int
