from dataclasses import dataclass

from Options import Choice, PerGameCommonOptions, StartInventoryPool

class CacheCount(Choice):
    """Number of distinct eligible containers to discover."""
    display_name = "Loot checks"
    option_short = 0
    option_standard = 1
    option_long = 2
    option_extended = 3
    option_marathon = 4
    option_epic = 5
    default = 3

    @property
    def total(self) -> int:
        return (60, 120, 240, 500, 1000, 2000)[self.value]

class Goal(Choice):
    """Receive the Survival Permit and complete the selected survival milestone."""
    display_name = "Survival objective"
    option_level_10 = 0
    option_level_20 = 1
    option_first_horde = 2
    option_level_40 = 3
    default = 2

@dataclass
class SurvivalOptions(PerGameCommonOptions):
    cache_count: CacheCount
    goal: Goal
    start_inventory_from_pool: StartInventoryPool
