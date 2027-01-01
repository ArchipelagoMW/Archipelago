import unittest
from unittest.mock import MagicMock

from CommonClient import ClientCommandProcessor


class TestDatapackageCommands(unittest.TestCase):
    def test_locations_hides_meta_locations(self) -> None:
        ctx = MagicMock()
        ctx.game = "Test Game"
        ctx.location_names = {"Test Game": {-2: "Server", -1: "Cheat Console", 1: "Loc 1", 2: "Loc 2"}}
        output: list[str] = []
        processor = ClientCommandProcessor(ctx)
        processor.output = output.append

        self.assertTrue(processor._cmd_locations())

        self.assertEqual(["Location Names for Test Game", "Loc 1", "Loc 2"], output)
