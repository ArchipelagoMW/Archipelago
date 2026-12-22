from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Entrance, Region

if TYPE_CHECKING:
    from .world import PoPTLCWorld

# A region is a container for locations ("checks"), which connects to other regions via "Entrance" objects.
# Many games will model their Regions after physical in-game places, but you can also have more abstract regions.
# For a location to be in logic, its containing region must be reachable.
# The Entrances connecting regions can have rules - more on that in rules.py.
# This makes regions especially useful for traversal logic ("Can the player reach this part of the map?")

# Every location must be inside a region, and you must have at least one region.
# This is why we create regions first, and then later we create the locations (in locations.py).


def create_and_connect_regions(world: PoPTLCWorld) -> None:
    create_all_regions(world)
    connect_regions(world)


def create_all_regions(world: PoPTLCWorld) -> None:
    # Creating a region is as simple as calling the constructor of the Region class.

    tutorial_invasion = Region("Tutorial Invasion", world.player, world.multiworld)
    tutorial_palace = Region("Tutorial Palace", world.player, world.multiworld)
    lower_city = Region("Lower City", world.player, world.multiworld)
    hyrcanian_forest = Region("Hyrcanian Forest", world.player, world.multiworld)
    tower_of_silence = Region("Tower of Silence", world.player, world.multiworld)
    upper_city_palace = Region("Upper City Palace", world.player, world.multiworld)
    # Let's put all these regions in a list.
    regions = [tutorial_invasion, tutorial_palace, lower_city, hyrcanian_forest, tower_of_silence, upper_city_palace]

    # Some regions may only exist if the player enables certain options.
    # In our case, the Hammer locks the top middle chest in its own room if the hammer option is enabled.
    # if world.options.tutorial:
        # tutorial = Region("Tutorial", world.player, world.multiworld)
        # regions.append(tutorial)

    # We now need to add these regions to multiworld.regions so that AP knows about their existence.
    world.multiworld.regions += regions


def connect_regions(world: PoPTLCWorld) -> None:
    # We have regions now, but still need to connect them to each other.
    # But wait, we no longer have access to the region variables we created in create_all_regions()!
    # Luckily, once you've submitted your regions to multiworld.regions,
    # you can get them at any time using world.get_region(...).

    tutorial_invasion = world.get_region("Tutorial Invasion")
    tutorial_palace = world.get_region("Tutorial Palace")
    lower_city = world.get_region("Lower City")
    hyrcanian_forest = world.get_region("Hyrcanian Forest")
    tower_of_silence = world.get_region("Tower of Silence")
    upper_city_palace = world.get_region("Upper City Palace")

    # Okay, now we can get connecting. For this, we need to create Entrances.
    # Entrances are inherently one-way, but crucially, AP assumes you can always return to the origin region.
    # One way to create an Entrance is by calling the Entrance constructor.
    # overworld_to_bottom_right_room = Entrance(world.player, "Overworld to Bottom Right Room", parent=overworld)
    # overworld.exits.append(overworld_to_bottom_right_room)


    # You can then connect the Entrance to the target region.
    # overworld_to_bottom_right_room.connect(bottom_right_room)

    # An even easier way is to use the region.connect helper.
    # overworld.connect(right_room, "Overworld to Right Room")
    # right_room.connect(final_boss_room, "Right Room to Final Boss Room")
    tutorial_invasion.connect(tutorial_palace, "First part of tutorial to second part of tutorial")
    tutorial_palace.connect(lower_city, "Second part of tutorial to lower city hub")
    lower_city.connect(hyrcanian_forest, "Lower City bottom to hyrcanian forest")
    lower_city.connect(tower_of_silence, "TEST Tower of silence")
    tower_of_silence.connect(upper_city_palace, "TEST Final boss")
    # The region.connect helper even allows adding a rule immediately.
    # We'll talk more about rule creation in the set_all_rules() function in rules.py.
    # overworld.connect(top_left_room, "Overworld to Top Left Room", lambda state: state.has("Key", world.player))

    # Some Entrances may only exist if the player enables certain options.
    # In our case, the Hammer locks the top middle chest in its own room if the hammer option is enabled.
    # In this case, we previously created an extra "Top Middle Room" region that we now need to connect to Overworld.
    # if world.options.hammer:
    #    top_middle_room = world.get_region("Top Middle Room")
    #    overworld.connect(top_middle_room, "Overworld to Top Middle Room")
    # if world.options.tutorial:
    #     tutorial = world.get_region("Tutorial")
    #     tutorial.connect(lower_city, "Both parts of tutorial to lower city entrance")