import hashlib
import json
import logging
import os
import zipfile
from typing import Dict, Any
from multiprocessing import Process
from importlib.resources import files
from pathlib import Path

import Utils
from BaseClasses import Item, Tutorial, ItemClassification
from worlds.AutoWorld import World, WebWorld
from worlds.LauncherComponents import Component, components, Type, SuffixIdentifier, icon_paths
from worlds.Files import APPlayerContainer
from . import Patches
from .Events import create_events
from .Items import item_table, NO100FItem
from .Locations import location_table, NO100FLocation
from .Options import NO100FOptions
from .Regions import create_regions
from .Rules import set_rules
from .names import ItemNames, ConnectionNames

def get_world_version():
    try:
        data = json.loads(
            files(__package__).joinpath("archipelago.json").read_text(encoding="utf-8") # Make sure archipelago.json has the right "world_version", and is inside the "no100f" folder.
        )

        version = data.get("world_version", "0.0.0")
        return tuple(int(x) for x in version.split("."))

    except Exception as e:
        print(f"Failed to load world version: {e}")
        return (0, 0, 0)

def run_client(ap_url=None):
    print('running Scooby-Doo! NO100F client')
    from worlds.no100f.NO100FClient import main  # lazy import
    file_types = (('NO100F Patch File', ('.apno100f',)), ('NGC iso', ('.gcm',)),)
    if ap_url:
        kwargs = {'patch_file': ap_url}
    else:
        kwargs = {'patch_file': Utils.open_filename("Select .apno100f", file_types)}
    p = Process(target=main, kwargs=kwargs)
    p.start()


components.append(
    Component("Scooby-Doo! NO100F Client",
              func=run_client,
              component_type=Type.CLIENT,
              file_identifier=SuffixIdentifier('.apno100f'),
              cli=True,
              icon="Scooby-Doo! Night of 100 Frights",
              )
)
icon_paths["Scooby-Doo! Night of 100 Frights"] = "ap:worlds.no100f/Assets/icon.png"

NO100F_HASH = "6f078c687c81e26b8e81127ba4b747ba"


class NO100FContainer(APPlayerContainer):
    hash = NO100F_HASH
    game = "Scooby-Doo! Night of 100 Frights"
    patch_file_ending: str = ".apno100f"
    result_file_ending: str = ".gcm"
    zip_version: int = 1
    logger = logging.getLogger("NO100FPatch")

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        if 'seed' in kwargs:
            self.include_monster_tokens: int = kwargs['include_monster_tokens']
            self.include_snacks: int = kwargs['include_snacks']
            self.include_keys: int = kwargs['include_keys']
            self.include_warpgates: int = kwargs['include_warpgates']
            self.completion_goal: int = kwargs['completion_goal']
            self.seed: bytes = kwargs['seed']
            del kwargs['include_monster_tokens']
            del kwargs['include_snacks']
            del kwargs['include_keys']
            del kwargs['include_warpgates']
            del kwargs['completion_goal']
            del kwargs['seed']
        super().__init__(*args, **kwargs)

    def write_contents(self, opened_zipfile: zipfile.ZipFile):
        super(NO100FContainer, self).write_contents(opened_zipfile)
        opened_zipfile.writestr("include_monster_tokens",
                                self.include_monster_tokens.to_bytes(1, "little"),
                                compress_type=zipfile.ZIP_STORED)
        opened_zipfile.writestr("include_snacks",
                                self.include_snacks.to_bytes(1, "little"),
                                compress_type=zipfile.ZIP_STORED)
        opened_zipfile.writestr("include_keys",
                                self.include_keys.to_bytes(1, "little"),
                                compress_type=zipfile.ZIP_STORED)
        opened_zipfile.writestr("include_warpgates",
                                self.include_warpgates.to_bytes(1, "little"),
                                compress_type=zipfile.ZIP_STORED)
        opened_zipfile.writestr("completion_goal",
                                self.completion_goal.to_bytes(1, "little"),
                                compress_type=zipfile.ZIP_STORED)
        opened_zipfile.writestr("zip_version",
                                self.zip_version.to_bytes(1, "little"),
                                compress_type=zipfile.ZIP_STORED)
        m = hashlib.md5()
        m.update(self.seed)
        opened_zipfile.writestr("seed",
                                m.digest(),
                                compress_type=zipfile.ZIP_STORED)

    def read_contents(self, opened_zipfile: zipfile.ZipFile) -> None:
        super(NO100FContainer, self).read_contents(opened_zipfile)

    @classmethod
    def get_int(cls, opened_zipfile: zipfile.ZipFile, name: str):
        if name not in opened_zipfile.namelist():
            cls.logger.warning(f"couldn't find {name} in patch file")
            return 0
        return int.from_bytes(opened_zipfile.read(name), "little")

    @classmethod
    def get_bool(cls, opened_zipfile: zipfile.ZipFile, name: str):
        if name not in opened_zipfile.namelist():
            cls.logger.warning(f"couldn't find {name} in patch file")
            return False
        return bool.from_bytes(opened_zipfile.read(name), "little")

    @classmethod
    def get_json_obj(cls, opened_zipfile: zipfile.ZipFile, name: str):
        if name not in opened_zipfile.namelist():
            cls.logger.warning(f"couldn't find {name} in patch file")
            return None
        with opened_zipfile.open(name, "r") as f:
            obj = json.load(f)
        return obj

    @classmethod
    def get_seed_hash(cls, opened_zipfile: zipfile.ZipFile):
        return opened_zipfile.read("seed")

    @classmethod
    async def apply_binary_changes(cls, opened_zipfile: zipfile.ZipFile, iso):
        cls.logger.info('--binary patching--')
        # get slot name and seed hash
        manifest = NO100FContainer.get_json_obj(opened_zipfile, "archipelago.json")
        slot_name = manifest["player_name"]
        slot_name_bytes = slot_name.encode('utf-8')
        slot_name_offset_rev0 = 0x1e0c9c
        slot_name_offset_rev1 = 0x1ef64c
        seed_hash = NO100FContainer.get_seed_hash(opened_zipfile)
        seed_hash_offset_rev0 = slot_name_offset_rev0 + 0x40
        seed_hash_offset_rev1 = slot_name_offset_rev1 + 0x40

        rev = determine_rev()

        if rev == 1:
            cls.logger.info('--REV 1 Game Detected--')
            # always apply these patches
            patches = [Patches.AP_SAVE_LOAD_REV1, Patches.UPGRADE_REWARD_FIX_REV1]
            # conditional patches
            include_monster_tokens = NO100FContainer.get_bool(opened_zipfile, "include_monster_tokens")
            include_snacks = NO100FContainer.get_bool(opened_zipfile, "include_snacks")
            if include_monster_tokens:
                patches += [Patches.MONSTER_TOKEN_FIX_REV1]
            if include_snacks:
                patches += [Patches.SNACK_REWARD_FIX_REV1]

            with open(iso, "rb+") as stream:
                # write patches
                for patch in patches:
                    cls.logger.info(f"applying patch {patches.index(patch) + 1}/{len(patches)}")
                    for addr, val in patch.items():
                        stream.seek(addr, 0)
                        if isinstance(val, bytes):
                            stream.write(val)
                        else:
                            stream.write(val.to_bytes(0x4, "big"))
                # write slot name
                cls.logger.debug(f"writing slot_name to 0x{slot_name_offset_rev1:x} ({slot_name_bytes})")
                stream.seek(slot_name_offset_rev1, 0)
                stream.write(slot_name_bytes)
                cls.logger.debug(f"writing seed_hash {seed_hash} to 0x{seed_hash_offset_rev1:x}")
                stream.seek(seed_hash_offset_rev1, 0)
                stream.write(seed_hash)
            cls.logger.info('--binary patching done--')

        else:
            cls.logger.info('--REV 0 Game Detected--')
            # always apply these patches
            patches = [Patches.AP_SAVE_LOAD, Patches.UPGRADE_REWARD_FIX]
            # conditional patches
            include_monster_tokens = NO100FContainer.get_bool(opened_zipfile, "include_monster_tokens")
            include_snacks = NO100FContainer.get_bool(opened_zipfile, "include_snacks")
            if include_monster_tokens:
                patches += [Patches.MONSTER_TOKEN_FIX]
            if include_snacks:
                patches += [Patches.SNACK_REWARD_FIX]

            with open(iso, "rb+") as stream:
                # write patches
                for patch in patches:
                    cls.logger.info(f"applying patch {patches.index(patch) + 1}/{len(patches)}")
                    for addr, val in patch.items():
                        stream.seek(addr, 0)
                        if isinstance(val, bytes):
                            stream.write(val)
                        else:
                            stream.write(val.to_bytes(0x4, "big"))
                # write slot name
                cls.logger.debug(f"writing slot_name to 0x{slot_name_offset_rev0:x} ({slot_name_bytes})")
                stream.seek(slot_name_offset_rev0, 0)
                stream.write(slot_name_bytes)
                cls.logger.debug(f"writing seed_hash {seed_hash} to 0x{seed_hash_offset_rev0:x}")
                stream.seek(seed_hash_offset_rev0, 0)
                stream.write(seed_hash)
            cls.logger.info('--binary patching done--')

    @classmethod
    def get_rom_path(cls) -> str:
        return get_base_rom_path()

    @classmethod
    def check_hash(cls):
        if not validate_hash():
            Exception(f"Supplied Base Rom does not match known MD5 for Scooby Doo! Night of 100 Frights.iso. "
                      "Get the correct game and version.")

    @classmethod
    def check_version(cls, opened_zipfile: zipfile.ZipFile) -> bool:
        version_bytes = opened_zipfile.read("zip_version")
        version = 0
        if version_bytes is not None:
            version = int.from_bytes(version_bytes, "little")
        if version != cls.zip_version:
            return False
        return True


def get_base_rom_path(file_name: str = "") -> str:
    if not file_name:
        file_name = "Scooby-Doo! Night of 100 Frights.iso"
    if not os.path.exists(file_name):
        file_name = Utils.user_path(file_name)
    return file_name


def validate_hash(file_name: str = ""):
    file_name = get_base_rom_path(file_name)
    with open(file_name, "rb") as file:
        base_rom_bytes = bytes(file.read())
    basemd5 = hashlib.md5()
    basemd5.update(base_rom_bytes)
    return NO100F_HASH == basemd5.hexdigest()

def determine_rev(file_name: str = ""):
    file_name = get_base_rom_path(file_name)
    rev = 0
    with open(file_name, "rb") as file:
        file.seek(7)
        byte_data = file.read(1)
        rev = byte_data[0]
    return rev


class NO100FWeb(WebWorld):
    tutorials = [Tutorial(
        "Multiworld Setup Guide",
        "A guide to playing the Scooby-Doo! Night of 100 Frights Randomizer.",
        "English",
        "setup_en.md",
        "setup/en",
        ["vgm5"]
    )]


class NightOf100FrightsWorld(World):
    """
    Scooby-Doo! Night of 100 Frights is a MetroidVania 3D Platformer game
    made by Heavy Iron Studios and published by THQ.

    The Mystery Gang are invited to the Mystic Manor by Holly, but shortly after arriving Scooby-Doo
    gets separated from the rest of the crew, Scooby must navigate a wide variety of levels to collect new inventions
    and scooby snacks so that he can explore new areas and look for his friends, while
    he fights off his old foes along the way.
    """
    game = "Scooby-Doo! Night of 100 Frights"
    options_dataclass = NO100FOptions
    options: NO100FOptions
    topology_present = False

    item_name_to_id = {name: data.id for name, data in item_table.items()}
    location_name_to_id = location_table
    web = NO100FWeb()

    # this is how we tell the Universal Tracker we want to use re_gen_passthrough
    @staticmethod
    def interpret_slot_data(slot_data: Dict[str, Any]) -> Dict[str, Any]:
        return slot_data

    # and this is how we tell Universal Tracker we don't need the yaml
    ut_can_gen_without_yaml = True

    def generate_early(self) -> None:
        # implement .yaml-less Universal Tracker support
        if getattr(self.multiworld, "generation_is_fake", False):
            if hasattr(self.multiworld, "re_gen_passthrough"):
                re_gen_passthrough = getattr(self.multiworld, "re_gen_passthrough")

                if "Scooby-Doo! Night of 100 Frights" in re_gen_passthrough:
                    slot_data = re_gen_passthrough["Scooby-Doo! Night of 100 Frights"]
                    self.options.death_link.value = slot_data["death_link"]
                    self.options.include_monster_tokens.value = slot_data["include_monster_tokens"]
                    self.options.include_keys.value = slot_data["include_keys"]
                    self.options.include_warpgates.value = slot_data["include_warpgates"]
                    self.options.include_snacks.value = slot_data["include_snacks"]
                    self.options.completion_goal.value = slot_data["completion_goal"]
                    self.options.boss_count.value = slot_data["boss_count"]
                    self.options.token_count.value = slot_data["token_count"]
                    self.options.snack_count.value = slot_data["snack_count"]
                    self.options.advanced_logic.value = slot_data["advanced_logic"]
                    self.options.expert_logic.value = slot_data["expert_logic"]
                    self.options.creepy_early.value = slot_data["creepy_early"]
                    self.options.speedster.value = slot_data["speedster"]

            return

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.snack_counter: int = 0

    def get_items(self):
        # Generate item pool
        itempool = [ItemNames.GumPower, ItemNames.SoapPower, ItemNames.PoundPower, ItemNames.HelmetPower,
                    ItemNames.ShockwavePower, ItemNames.BootsPower, ItemNames.PlungerPower, ItemNames.ShovelPower]
        itempool += [ItemNames.ProgressiveJump] * 2
        itempool += [ItemNames.ProgressiveSneak] * 3
        itempool += [ItemNames.SoapAmmoUpgrade] * 8
        itempool += [ItemNames.GumAmmoUpgrade] * 7
        if self.options.include_snacks:
            itempool += [ItemNames.Snack] * 5288
        if self.options.include_monster_tokens:
            itempool += [ItemNames.MT_PROGRESSIVE] * 21
        if self.options.include_keys == 1:
            itempool += [ItemNames.Hedge_Key, ItemNames.Fishing_Key, ItemNames.Clamor1_Key, ItemNames.Clamor4_Key,
                         ItemNames.Gusts1_Key, ItemNames.Tomb1_Key]  # Single Keys
            itempool += [ItemNames.Tomb3_Key] * 2  # Double Keys
            itempool += [ItemNames.Cellar2_Key, ItemNames.Graveplot_Key, ItemNames.Attic_Key, ItemNames.Creepy3_Key,
                         ItemNames.DLD_Key] * 3  # Triple Keys
            itempool += [ItemNames.Cellar3_Key, ItemNames.Cavein_Key, ItemNames.FishyClues_Key, ItemNames.MYM_Key,
                         ItemNames.Coast_Key, ItemNames.Knight_Key,
                         ItemNames.Gusts2_Key, ItemNames.Shiver_Key] * 4  # Quad Keys
            itempool += [ItemNames.Creepy2_Key] * 5  # Penta Keys
        if self.options.include_keys == 2:
            itempool += [ItemNames.Hedge_Key, ItemNames.Fishing_Key, ItemNames.Clamor1_Key, ItemNames.Clamor4_Key,
                         ItemNames.Gusts1_KeyRing, ItemNames.Tomb1_KeyRing, ItemNames.Tomb3_KeyRing,
                         ItemNames.Cellar2_KeyRing,
                         ItemNames.Graveplot_KeyRing, ItemNames.Attic_KeyRing, ItemNames.Creepy3_KeyRing,
                         ItemNames.DLD_KeyRing, ItemNames.Cellar3_KeyRing, ItemNames.Cavein_KeyRing,
                         ItemNames.FishyClues_KeyRing, ItemNames.MYM_KeyRing,
                         ItemNames.Coast_KeyRing, ItemNames.Knight_KeyRing, ItemNames.Gusts2_KeyRing,
                         ItemNames.Shiver_KeyRing, ItemNames.Creepy2_KeyRing]
            itempool += [ItemNames.FillerSnack] * 39
        if self.options.include_warpgates:
            itempool += [ItemNames.Cellar4_Warp, ItemNames.Cliff4_Warp, ItemNames.Hedge4_Warp, ItemNames.Hedge6_Warp,
                         ItemNames.Hedge9_Warp, ItemNames.Fish3_Warp, ItemNames.Fish7_Warp, ItemNames.Balc1_Warp,
                         ItemNames.Balc4_Warp, ItemNames.Balc6_Warp, ItemNames.Grave1_Warp, ItemNames.Grave5_Warp,
                         ItemNames.Grave8_Warp, ItemNames.Manor3_Warp, ItemNames.Manor6_Warp, ItemNames.LH14_Warp,
                         ItemNames.LH15_Warp, ItemNames.LH18_Warp, ItemNames.SP3_Warp, ItemNames.SP5_Warp,
                         ItemNames.Roof3_Warp, ItemNames.SL2_Warp, ItemNames.Wreck22_Warp, ItemNames.Wreck26_Warp,
                         ItemNames.MG_Warp]

        # adjust for starting inv prog. items
        for item in self.multiworld.precollected_items[self.player]:
            if item.name in itempool and item.advancement:
                itempool.remove(item.name)
                itempool+=[self.get_filler_item_name()]

        # Convert itempool into real items
        itempool = list(map(lambda name: self.create_item(name), itempool))
        return itempool

    def create_items(self):
        self.multiworld.itempool += self.get_items()

    def get_filler_item_name(self) -> str:
        return self.random.choice(["Scooby Snack", "Scooby Snack Box"])

    def set_rules(self):
        create_events(self.multiworld, self.player)
        set_rules(self.multiworld, self.options, self.player)

    def create_regions(self):
        create_regions(self.multiworld, self.options, self.player)

    def get_options_as_dict(self) -> Dict[str, Any]:
       return self.options.as_dict(
          "death_link",
          "include_monster_tokens",
          "include_keys",
          "include_warpgates",
          "include_snacks",
          "completion_goal",
          "boss_count",
          "token_count",
          "snack_count",
          "advanced_logic",
          "expert_logic",
          "creepy_early",
          "speedster"
       )

    def fill_slot_data(self):
        slot_data = self.get_options_as_dict()
        slot_data["world_version"] = list(get_world_version())
        return slot_data
    def create_item(self, name: str,) -> Item:
        item_data = item_table[name]
        classification = item_data.classification

        if name == ItemNames.Snack:
            self.snack_counter += 1
            if (self.options.include_snacks and self.options.snack_count.value > 850 and
                    self.options.completion_goal > 3):
                if self.snack_counter > self.options.snack_count:
                    classification = ItemClassification.filler

            else:
                if self.snack_counter > 850:
                    classification = ItemClassification.filler

        item = NO100FItem(name, classification, item_data.id, self.player)

        return item

    def generate_output(self, output_directory: str) -> None:
        patch = NO100FContainer(path=os.path.join(output_directory,
                                f"{self.multiworld.get_out_file_name_base(self.player)}"
                                f"{NO100FContainer.patch_file_ending}"),
                                player=self.player,
                                player_name=self.player_name,
                                include_monster_tokens=bool(self.options.include_monster_tokens.value),
                                include_snacks=bool(self.options.include_snacks.value),
                                include_keys=bool(self.options.include_keys.value),
                                include_warpgates=bool(self.options.include_warpgates.value),
                                completion_goal=bool(self.options.completion_goal.value),
                                seed=self.multiworld.seed_name.encode('utf-8'),
                                )
        patch.write()
