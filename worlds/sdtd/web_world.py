from BaseClasses import Tutorial
from worlds.AutoWorld import WebWorld


class SurvivalWebWorld(WebWorld):
    game = "7 Days to Die"
    theme = "stone"
    game_info_languages = ["en", "fr"]
    tutorials = [
        Tutorial("Multiworld Setup Guide", "Install and connect Archipelago Survival.", "English",
                 "setup_en.md", "setup/en", ["Chris"]),
        Tutorial("Multiworld Setup Guide", "Install and connect Archipelago Survival.", "French",
                 "setup_fr.md", "setup/fr", ["Chris"]),
    ]
