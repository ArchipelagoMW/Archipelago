from logging import debug, error, info
from typing import TYPE_CHECKING, Dict, List, Set, Tuple

from BaseClasses import CollectionState, Item, Location, LocationProgressType

from .data import static_logic as static_witness_logic

if TYPE_CHECKING:
    from . import WitnessWorld


def get_available_early_locations(world: "WitnessWorld") -> List[Location]:
    # Pick an early item to put on Tutorial Gate Open.
    # Done after plando to avoid conflicting with it.
    # Done in fill_hook because multiworld itempool manipulation is not allowed in pre_fill.

    # Prioritize Tutorial locations in a specific order
    tutorial_checks_in_order = [
        "Tutorial Gate Open",
        "Tutorial Back Left",
        "Tutorial Back Right",
        "Tutorial Front Left",
        "Tutorial First Hallway Straight",
        "Tutorial First Hallway Bend",
        "Tutorial Patio Floor",
        "Tutorial First Hallway EP",
        "Tutorial Cloud EP",
        "Tutorial Patio Flowers EP",
    ]
    available_locations = [
        world.get_location(location_name) for location_name in tutorial_checks_in_order
        if location_name in world.reachable_early_locations  # May not actually be sphere 1 (e.g. Obelisk Keys for EPs)
    ]

    # Then, add the rest of sphere 1 in "game order"
    available_locations += sorted(
        (
            world.get_location(location_name) for location_name in world.reachable_early_locations
            if location_name not in tutorial_checks_in_order
        ),
        key=lambda location_object: static_witness_logic.ENTITIES_BY_NAME[location_object.name]["order"]
    )

    return [
        location for location in available_locations
        if not location.item and location.progress_type != LocationProgressType.EXCLUDED
    ]


def get_eligible_items_by_type_in_random_order(world: "WitnessWorld") -> Dict[str, List[str]]:
    eligible_early_items_by_type = world.player_items.get_early_items({item.name for item in world.own_itempool})

    for item_list in eligible_early_items_by_type.values():
        world.random.shuffle(item_list)

    return eligible_early_items_by_type


def find_own_items_with_indices_in_itempool(
    world: "WitnessWorld", itempool: List[Item], ids_to_find: Set[int]
) -> List[Tuple[int, Item]]:
    local_player = world.player
    return [
        (i, item) for i, item in enumerate(itempool) if item.player == local_player and item.code in ids_to_find
    ]


def place_early_items(world: "WitnessWorld", prog_itempool: List[Item], fill_locations: List[Location]) -> None:
    if not world.options.early_good_items.value:
        return

    # Get a list of good early locations in a determinstic order
    eligible_early_locations = get_available_early_locations(world)
    # Get a list of good early items of each desired item type
    eligible_early_item_names_by_type = get_eligible_items_by_type_in_random_order(world)

    if not eligible_early_item_names_by_type:
        return

    # Get the ids of all eligible items from all categories
    all_eligible_item_ids = {
        world.item_name_to_id[item_name]
        for item_list in eligible_early_item_names_by_type.values()
        for item_name in item_list
    }

    # Find every eligible item in the itempool, by index
    all_eligible_items_with_indices_in_itempool = find_own_items_with_indices_in_itempool(
        world, prog_itempool, all_eligible_item_ids
    )

    # Now that we have the locations, the eligible items, and the list of items by category, we do the actual placing.
    placements = find_suitable_placements_for_items_by_category(
        world,
        all_eligible_items_with_indices_in_itempool,
        eligible_early_locations,
        eligible_early_item_names_by_type
    )

    # Go in reverse so we can pop from the itempool by index
    placements.sort(key=lambda location_item_and_item_index: location_item_and_item_index[2], reverse=True)
    for placed_location, placed_item, placed_item_index in placements:
        placed_location.place_locked_item(placed_item)
        fill_locations.remove(placed_location)
        prog_itempool.pop(placed_item_index)


def find_suitable_placements_for_items_by_category(
    world: "WitnessWorld",
    items: List[Tuple[int, Item]],
    target_locations: List[Location],
    item_names_by_category: Dict[str, List[str]],
) -> List[Tuple[Location, Item, int]]:
    # make a lookup by item name
    all_eligible_items_with_indices_by_name: dict[str, List[tuple[int, Item]]] = {}
    for index, item in items:
        all_eligible_items_with_indices_by_name.setdefault(item.name, []).append((index, item))

    # location.can_fill needs a CollectionState to be passed in, even when check_access is False.
    fake_collection_state = CollectionState(world.multiworld)

    placements: List[Tuple[Location, Item, int]] = []

    for category, eligible_item_names in item_names_by_category.items():
        if not eligible_item_names:
            info(
                "The Witness Early Good Item: ",
                f"Category {category} was selected for player {world.player_name}, but the itempool has no eligible "
                "items of this type (most likely due to player options).")
            continue

        for eligible_item_name in eligible_item_names:
            if eligible_item_name not in all_eligible_items_with_indices_by_name:
                continue

            index, item = all_eligible_items_with_indices_by_name[eligible_item_name][0]

            for location in target_locations:
                if not location.can_fill(fake_collection_state, item, check_access=False):
                    debug(
                        "The Witness Early Good Item: "
                        f"Could not place item {eligible_item_name} onto {location.name} for player {world.player} "
                        f'as part of category "{category}".'
                    )
                    continue

                # Remove item so it can't be placed again if it shows up in a future category
                # (Items can't currently be part of multiple categories,
                # but this is written to support that theoretical feature in the future)
                all_eligible_items_with_indices_by_name[eligible_item_name].pop(0)
                target_locations.remove(location)
                placements.append((location, item, index))
                break
            else:
                error(
                    "The Witness Early Good Item: "
                    f"Found no location that {eligible_item_name} could be placed on for player "
                    f"{world.player_name}."
                )
                continue

            break
        else:
            error(
                "The Witness Early Good Item: "
                f"None of the items could be placed for category {category} for player {world.player_name}"
            )

    return placements
