from .TestDungeon import TestDungeon
from worlds.alttp.PotShuffle import FilledPot, POT_KEY


class TestSwampPalace(TestDungeon):

    def testSwampPalace(self):
        self.starting_regions = ['Swamp Palace (Entrance)']
        self.run_tests([
            ["Swamp Palace - Entrance", False, []],
            ["Swamp Palace - Entrance", False, [], ['Flippers']],
            ["Swamp Palace - Entrance", False, [], ['Open Floodgate']],
            ["Swamp Palace - Entrance", True, ['Open Floodgate', 'Flippers']],

            ["Swamp Palace - Big Chest", False, []],
            ["Swamp Palace - Big Chest", False, [], ['Flippers']],
            ["Swamp Palace - Big Chest", False, [], ['Open Floodgate']],
            ["Swamp Palace - Big Chest", False, [], ['Hammer']],
            ["Swamp Palace - Big Chest", False, [], ['Big Key (Swamp Palace)']],
            ["Swamp Palace - Big Chest", False, [], ['Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)']],
            ["Swamp Palace - Big Chest", True, ['Open Floodgate', 'Big Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Flippers', 'Hammer']],

            ["Swamp Palace - Big Key Chest", False, []],
            ["Swamp Palace - Big Key Chest", False, [], ['Flippers']],
            ["Swamp Palace - Big Key Chest", False, [], ['Open Floodgate']],
            ["Swamp Palace - Big Key Chest", False, [], ['Hammer']],
            ["Swamp Palace - Big Key Chest", False, [], ['Small Key (Swamp Palace)']],
            ["Swamp Palace - Big Key Chest", True, ['Open Floodgate', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Flippers', 'Hammer']],

            ["Swamp Palace - Map Chest", False, []],
            ["Swamp Palace - Map Chest", False, [], ['Flippers']],
            ["Swamp Palace - Map Chest", False, [], ['Open Floodgate']],
            ["Swamp Palace - Map Chest", False, [], ['Small Key (Swamp Palace)']],
            ["Swamp Palace - Map Chest", False, [], ['Bomb Upgrade (+5)', 'Bomb Upgrade (+10)', 'Bomb Upgrade (50)']],
            ["Swamp Palace - Map Chest", True, ['Bomb Upgrade (+5)', 'Open Floodgate', 'Small Key (Swamp Palace)', 'Flippers']],

            ["Swamp Palace - West Chest", False, []],
            ["Swamp Palace - West Chest", False, [], ['Flippers']],
            ["Swamp Palace - West Chest", False, [], ['Open Floodgate']],
            ["Swamp Palace - West Chest", False, [], ['Hammer']],
            ["Swamp Palace - West Chest", False, [], ['Small Key (Swamp Palace)']],
            ["Swamp Palace - West Chest", True, ['Open Floodgate', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Flippers', 'Hammer']],

            ["Swamp Palace - Compass Chest", False, []],
            ["Swamp Palace - Compass Chest", False, [], ['Flippers']],
            ["Swamp Palace - Compass Chest", False, [], ['Open Floodgate']],
            ["Swamp Palace - Compass Chest", False, [], ['Hammer']],
            ["Swamp Palace - Compass Chest", False, [], ['Small Key (Swamp Palace)']],
            ["Swamp Palace - Compass Chest", True, ['Open Floodgate', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Flippers', 'Hammer']],

            ["Swamp Palace - Flooded Room - Left", False, []],
            ["Swamp Palace - Flooded Room - Left", False, [], ['Flippers']],
            ["Swamp Palace - Flooded Room - Left", False, [], ['Open Floodgate']],
            ["Swamp Palace - Flooded Room - Left", False, [], ['Hammer']],
            ["Swamp Palace - Flooded Room - Left", False, [], ['Hookshot']],
            ["Swamp Palace - Flooded Room - Left", False, [], ['Small Key (Swamp Palace)']],
            ["Swamp Palace - Flooded Room - Left", True, ['Open Floodgate', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)',  'Small Key (Swamp Palace)', 'Flippers', 'Hammer', 'Hookshot']],

            ["Swamp Palace - Flooded Room - Right", False, []],
            ["Swamp Palace - Flooded Room - Right", False, [], ['Flippers']],
            ["Swamp Palace - Flooded Room - Right", False, [], ['Open Floodgate']],
            ["Swamp Palace - Flooded Room - Right", False, [], ['Hammer']],
            ["Swamp Palace - Flooded Room - Right", False, [], ['Hookshot']],
            ["Swamp Palace - Flooded Room - Right", False, [], ['Small Key (Swamp Palace)']],
            ["Swamp Palace - Flooded Room - Right", True, ['Open Floodgate', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Flippers', 'Hammer', 'Hookshot']],

            ["Swamp Palace - Waterfall Room", False, []],
            ["Swamp Palace - Waterfall Room", False, [], ['Flippers']],
            ["Swamp Palace - Waterfall Room", False, [], ['Open Floodgate']],
            ["Swamp Palace - Waterfall Room", False, [], ['Hammer']],
            ["Swamp Palace - Waterfall Room", False, [], ['Hookshot']],
            ["Swamp Palace - Waterfall Room", False, [], ['Small Key (Swamp Palace)']],
            ["Swamp Palace - Waterfall Room", True, ['Open Floodgate', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Flippers', 'Hammer', 'Hookshot']],

            ["Swamp Palace - Boss", False, []],
            ["Swamp Palace - Boss", False, [], ['Flippers']],
            ["Swamp Palace - Boss", False, [], ['Open Floodgate']],
            ["Swamp Palace - Boss", False, [], ['Hammer']],
            ["Swamp Palace - Boss", False, [], ['Hookshot']],
            ["Swamp Palace - Boss", False, [], ['Small Key (Swamp Palace)']],
            ["Swamp Palace - Boss", True, ['Open Floodgate', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Flippers', 'Hammer', 'Hookshot']],
        ])

    def testSwampPalacePotShuffleHookshotKeyLogic(self):
        self.rebuild_with_pot_shuffle(self.get_test_pot_shuffle_state())
        self.starting_regions = ['Swamp Palace (Entrance)']
        baseline = ['Open Floodgate', 'Flippers',
                    'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)']
        self.run_tests([
            ["Swamp Palace - Hookshot Pot Key", False, baseline],
            ["Swamp Palace - Hookshot Pot Key", False, baseline + ['Hammer']],
            ["Swamp Palace - Hookshot Pot Key", False, baseline + ['Hookshot']],
            ["Swamp Palace - Hookshot Pot Key", True, baseline + ['Hammer', 'Hookshot']],
        ])

        self.rebuild_with_pot_shuffle(self.get_test_pot_shuffle_state({
            0x36: (FilledPot(108, 4, POT_KEY),),
        }))
        self.starting_regions = ['Swamp Palace (Entrance)']
        baseline = ['Open Floodgate', 'Flippers',
                    'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)']
        self.run_tests([
            ["Swamp Palace - Hookshot Pot Key", False, baseline],
            ["Swamp Palace - Hookshot Pot Key", False, baseline + ['Hammer']],
            ["Swamp Palace - Hookshot Pot Key", False, baseline + ['Hookshot']],
            ["Swamp Palace - Hookshot Pot Key", True, baseline + ['Bomb Upgrade (+5)']],
        ])

    def testSwampPalacePotShuffleWaterwayKeyLogic(self):
        self.rebuild_with_pot_shuffle(self.get_test_pot_shuffle_state())
        self.starting_regions = ['Swamp Palace (Entrance)']
        baseline = ['Open Floodgate', 'Flippers', 'Hammer', 'Hookshot',
                    'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)',
                    'Small Key (Swamp Palace)', 'Small Key (Swamp Palace)']
        self.run_tests([
            ["Swamp Palace - Waterway Pot Key", True, baseline],
        ])

        self.rebuild_with_pot_shuffle(self.get_test_pot_shuffle_state({
            0x16: (FilledPot(240, 19, POT_KEY),),
        }))
        self.starting_regions = ['Swamp Palace (Entrance)']
        self.run_tests([
            ["Swamp Palace - Waterway Pot Key", False, baseline],
            ["Swamp Palace - Waterway Pot Key", True, baseline + ['Bomb Upgrade (+5)']],
        ])

    def testSwampPalacePotShuffleTrench2KeyLogic(self):
        self.rebuild_with_pot_shuffle(self.get_test_pot_shuffle_state())
        self.starting_regions = ['Swamp Palace (Center)']
        self.run_tests([
            ["Swamp Palace - Trench 2 Pot Key", True, []],
        ])

        self.rebuild_with_pot_shuffle(self.get_test_pot_shuffle_state({
            0x35: (FilledPot(20, 8, POT_KEY),),
        }))
        self.starting_regions = ['Swamp Palace (Center)']
        swamp_keys = ['Small Key (Swamp Palace)'] * 6
        self.run_tests([
            ["Swamp Palace - Trench 2 Pot Key", False, []],
            ["Swamp Palace - Trench 2 Pot Key", False, swamp_keys[:5]],
            ["Swamp Palace - Trench 2 Pot Key", True, swamp_keys],
        ])
