from typing import Any

from BaseClasses import Item, ItemClassification, Location, Region
from worlds.AutoWorld import World

from .catalog import CACHE_BASE, FIXED, ITEMS, MAX_CACHES
from .options import SurvivalOptions
from .web_world import SurvivalWebWorld

GOALS = (
    "Milestone: Level 10",
    "Milestone: Level 20",
    "Milestone: Survive First Horde Night",
    "Milestone: Level 40",
)


class SurvivalItem(Item):
    game = "7 Days to Die"


class SurvivalLocation(Location):
    game = "7 Days to Die"


class SurvivalWorld(World):
    """Explore, craft and survive while exchanging discoveries with other games."""

    game = "7 Days to Die"
    web = SurvivalWebWorld()
    options_dataclass = SurvivalOptions
    options: SurvivalOptions
    item_name_to_id = ITEMS
    location_name_to_id = {
        **FIXED,
        **{f"Loot: Cache {i:03d}": CACHE_BASE + i for i in range(1, MAX_CACHES + 1)},
    }
    item_name_groups = {
        "Magazines": {name for name in ITEMS if name.endswith("SkillMagazine")},
        "Resources": {name for name in ITEMS if name.startswith("resource")},
    }
    location_name_groups = {
        "Loot": {name for name in location_name_to_id if name.startswith("Loot:")},
        "Crafting": {name for name in FIXED if name.startswith("Craft:")},
        "Biomes": {name for name in FIXED if name.startswith("Biome:")},
        "Trader quests": {name for name in FIXED if name.startswith("Quest:")},
    }

    def active_locations(self) -> dict[str, int]:
        return {
            **FIXED,
            **{f"Loot: Cache {i:03d}": CACHE_BASE + i for i in range(1, self.options.cache_count.total + 1)},
        }

    def create_item(self, name: str) -> SurvivalItem:
        classification = ItemClassification.progression if name == "Survival Permit" else ItemClassification.useful
        return SurvivalItem(name, classification, ITEMS[name], self.player)

    def get_filler_item_name(self) -> str:
        # Only repeatable rewards; the permit must never be selected as filler.
        return self.random.choice([name for name in ITEMS if name != "Survival Permit"])

    def create_regions(self) -> None:
        menu = Region("Menu", self.player, self.multiworld)
        survival = Region("Survival", self.player, self.multiworld)
        survival.add_locations(self.active_locations(), SurvivalLocation)
        victory = SurvivalLocation(self.player, "Survival Complete", None, survival)
        survival.locations.append(victory)
        victory.place_locked_item(SurvivalItem("Victory", ItemClassification.progression, None, self.player))
        menu.connect(survival)
        self.multiworld.regions.extend([menu, survival])

    def create_items(self) -> None:
        count = len(self.active_locations())
        pool = ["Survival Permit", *[name for name in ITEMS if name != "Survival Permit"]]
        pool.extend(self.get_filler_item_name() for _ in range(count - len(pool)))
        self.multiworld.itempool.extend(self.create_item(name) for name in pool)

    def set_rules(self) -> None:
        # Vanilla progression remains available without AP items. The physical milestone is checked by the client;
        # the logical event represents the milestone and receiving the permit, rather than a timed simulation.
        milestone = self.multiworld.get_location(GOALS[self.options.goal.value], self.player)
        victory = self.multiworld.get_location("Survival Complete", self.player)
        victory.access_rule = lambda state: milestone.can_reach(state) and state.has("Survival Permit", self.player)
        self.multiworld.completion_condition[self.player] = lambda state: state.has("Victory", self.player)

    def fill_slot_data(self) -> dict[str, Any]:
        return {"protocol": 1, "cache_count": self.options.cache_count.total, "goal": self.options.goal.value}
