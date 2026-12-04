from unittest import TestCase

from .bases import SurvivalTestBase
from ..catalog import CACHE_BASE, FIXED, ITEMS, MAX_CACHES
from ..options import CacheCount


class TestCatalog(TestCase):
    def test_identifiers(self) -> None:
        self.assertEqual(len(set(ITEMS.values())), len(ITEMS))
        self.assertEqual(len(set(FIXED.values())), len(FIXED))
        self.assertFalse(set(FIXED.values()) & set(range(CACHE_BASE + 1, CACHE_BASE + MAX_CACHES + 1)))

    def test_cache_counts(self) -> None:
        for i, count in enumerate((60, 120, 240, 500, 1000, 2000)):
            with self.subTest(count=count):
                self.assertEqual(CacheCount(i).total, count)


class TestSurvival(SurvivalTestBase):
    options = {"cache_count": "short", "goal": "first_horde"}

    def test_permit_required(self) -> None:
        self.assertBeatable(False)
        self.collect_by_name("Survival Permit")
        self.assertBeatable(True)

    def test_pool_and_protocol(self) -> None:
        self.assertEqual(len(self.world.active_locations()), 105)
        self.assertEqual(self.world.fill_slot_data(), {"protocol": 1, "cache_count": 60, "goal": 2})
        for _ in range(50):
            self.assertNotEqual(self.world.get_filler_item_name(), "Survival Permit")


class TestEpic(SurvivalTestBase):
    options = {"cache_count": "epic", "goal": "level_40"}

    def test_epic_size(self) -> None:
        self.assertEqual(len(self.world.active_locations()), 2045)
        self.assertEqual(self.world.fill_slot_data()["goal"], 3)

class TestStartingPermit(SurvivalTestBase):
    options = {
        "cache_count": "short",
        "goal": "level_10",
        "start_inventory_from_pool": {"Survival Permit": 1},
    }

    def test_pool_option_is_recognized(self) -> None:
        self.assertEqual(self.world.options.start_inventory_from_pool.value, {"Survival Permit": 1})
        self.assertEqual(self.world.create_item("Survival Permit").code, ITEMS["Survival Permit"])
