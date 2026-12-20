import functools
import math
from collections.abc import Iterable
from typing import Any

from ..data.animal import IncubatorSource, OstrichIncubatorSource
from ..data.artisan import MachineSource
from ..data.fish_data import FishingSource
from ..data.game_item import AllRegionsSource, CustomRuleSource, GameItem, GenericSource, Source
from ..data.harvest import (
    ArtifactSpotSource,
    ForagingSource,
    FruitBatsSource,
    HarvestCropSource,
    HarvestFruitTreeSource,
    MushroomCaveSource,
)
from ..data.monster_data import MonsterSource
from ..data.recipe_source import (
    CutsceneSource,
    FriendshipSource,
    MasterySource,
    QueenOfSauceSource,
    QuestSource,
    SkillSource,
    SpecialOrderSource,
    StarterSource,
)
from ..data.shop import (
    ArtifactTroveSource,
    FishingTreasureChestSource,
    HatMouseSource,
    MysteryBoxSource,
    PrizeMachineSource,
    ShopSource,
    TailoringSource,
)
from ..strings.ap_names.ap_option_names import CustomLogicOptionName
from ..strings.currency_names import Currency
from ..strings.skill_names import Skill
from ..strings.tv_channel_names import Channel
from .base_logic import BaseLogic, BaseLogicMixin


class SourceLogicMixin(BaseLogicMixin):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.source = SourceLogic(*args, **kwargs)


class SourceLogic(BaseLogic):

    def has_access_to_item(self, item: GameItem):
        rules = []

        if self.content.features.cropsanity.is_included(item):
            cropsanity_prog_item_name = self.content.features.cropsanity.to_prog_item_name(item.name)
            unlock_rule = self.logic.received(cropsanity_prog_item_name)
            if CustomLogicOptionName.critical_free_samples in self.options.custom_logic:
                return unlock_rule
            rules.append(unlock_rule)

        rules.append(self.logic.source.has_access_to_any(item.sources))
        return self.logic.and_(*rules)

    def has_access_to_any(self, sources: Iterable[Source]):
        return self.logic.or_(*(self.logic.source.has_access_to(source) & self.logic.requirement.meet_all_requirements(source.other_requirements)
                                for source in sources))

    def has_access_to_any_with_multiplier(self, sources: Iterable[Source], multiplier_money: float, multiplier_other: float = 1.0):
        multiplied_sources = []
        for source in sources:
            # There might be other source types to multiply later, but for now it's the only one so I didn't code them all
            if isinstance(source, ShopSource):
                price_multiplier = multiplier_money if source.currency == Currency.money else multiplier_other
                multiplied_source = ShopSource(shop_region=source.shop_region,
                                               price=math.ceil(source.price * price_multiplier),
                                               items_price=tuple((math.ceil(price * multiplier_other), item) for price, item in source.items_price) if source.items_price else None,
                                               seasons=source.seasons,
                                               currency=source.currency,
                                               forbidden_items=source.forbidden_items,
                                               other_requirements=source.other_requirements)
            else:
                multiplied_source = source
            multiplied_sources.append(multiplied_source)
        return self.logic.or_(*(self.logic.source.has_access_to(source) & self.logic.requirement.meet_all_requirements(source.other_requirements)
                                for source in multiplied_sources))

    def has_access_to_any_without_other_requirements(self, sources: Iterable[Source]):
        return self.logic.or_(*(self.logic.source.has_access_to(source) for source in sources))

    def has_access_to_any_without_other_requirements_of_types(
        self, sources: Iterable[Source], bypassed_requirement_types: Iterable[type]
    ):
        if bypassed_requirement_types is None:
            return self.has_access_to_any(sources)
        rules = []
        for source in sources:
            access_rule = self.logic.source.has_access_to(source)
            valid_requirements = []
            for requirement in source.other_requirements:
                if not any(isinstance(requirement, bypass_type) for bypass_type in bypassed_requirement_types):
                    valid_requirements.append(requirement)
            requirements_rule = self.logic.requirement.meet_all_requirements(valid_requirements)
            rules.append(access_rule & requirements_rule)
        return self.logic.or_(*rules)

    @functools.singledispatchmethod
    def has_access_to(self, source: Any):
        raise ValueError(f"Sources of type{type(source)} have no rule registered.")

    @has_access_to.register
    def _(self, source: GenericSource):
        return self.logic.region.can_reach_any(*source.regions) if source.regions else self.logic.true_

    @has_access_to.register
    def _(self, source: AllRegionsSource):
        return self.logic.region.can_reach_all(*source.regions) if source.regions else self.logic.true_

    @has_access_to.register
    def _(self, source: CustomRuleSource):
        return source.create_rule(self.logic)

    @has_access_to.register
    def _(self, source: ForagingSource):
        return self.logic.harvesting.can_forage_from(source)

    @has_access_to.register
    def _(self, _: FruitBatsSource):
        return self.logic.harvesting.can_harvest_from_fruit_bats

    @has_access_to.register
    def _(self, _: MushroomCaveSource):
        return self.logic.harvesting.can_harvest_from_mushroom_cave

    @has_access_to.register
    def _(self, source: ShopSource):
        return self.logic.money.can_shop_from(source)

    @has_access_to.register
    def _(self, source: HatMouseSource):
        return self.logic.money.can_shop_from_hat_mouse(source)

    @has_access_to.register
    def _(self, source: HarvestFruitTreeSource):
        return self.logic.harvesting.can_harvest_tree_from(source)

    @has_access_to.register
    def _(self, source: HarvestCropSource):
        return self.logic.harvesting.can_harvest_crop_from(source)

    @has_access_to.register
    def _(self, source: IncubatorSource):
        return self.logic.animal.can_incubate(source.egg_item)

    @has_access_to.register
    def _(self, source: OstrichIncubatorSource):
        return self.logic.animal.can_ostrich_incubate(source.egg_item)

    @has_access_to.register
    def _(self, source: MachineSource):
        return self.logic.artisan.can_produce_from(source)

    @has_access_to.register
    def _(self, source: MysteryBoxSource):
        return self.logic.grind.can_grind_mystery_boxes(source.amount)

    @has_access_to.register
    def _(self, source: ArtifactTroveSource):
        return self.logic.grind.can_grind_artifact_troves(source.amount)

    @has_access_to.register
    def _(self, source: PrizeMachineSource):
        return self.logic.grind.can_grind_prize_tickets(source.amount)

    @has_access_to.register
    def _(self, source: FishingTreasureChestSource):
        return self.logic.grind.can_grind_fishing_treasure_chests(source.amount)

    @has_access_to.register
    def _(self, source: ArtifactSpotSource):
        return self.logic.grind.can_grind_artifact_spots(source.amount)

    @has_access_to.register
    def _(self, source: MonsterSource):
        return self.logic.monster.can_kill_any(source.monsters, source.amount_tier)

    @has_access_to.register
    def _(self, source: TailoringSource):
        return self.logic.tailoring.can_tailor(*source.tailoring_items)

    @has_access_to.register
    def _(self, source: FishingSource):
        return self.logic.fishing.can_fish_at(source.region) & self.logic.skill.has_level(Skill.fishing, source.fishing_level) & self.logic.tool.has_fishing_rod(source.minimum_rod)

    @has_access_to.register
    def _(self, source: CutsceneSource):
        return self.logic.region.can_reach(source.region) & self.logic.relationship.has_hearts(source.friend, source.hearts) & self.logic.requirement.meet_all_requirements(source.other_requirements)
    
    @has_access_to.register
    def _(self, source: FriendshipSource):
        return self.logic.relationship.has_hearts(source.friend, source.hearts)

    @has_access_to.register
    def _(self, source: QueenOfSauceSource):
        return self.logic.action.can_watch(Channel.queen_of_sauce) & self.logic.season.has(source.season)

    @has_access_to.register
    def _(self, source: SkillSource):
        return self.logic.skill.has_level(source.skill, source.level)

    @has_access_to.register
    def _(self, source: StarterSource):
        return self.logic.requirement.meet_all_requirements(source.other_requirements)

    @has_access_to.register
    def _(self, source: SpecialOrderSource):
        return self.logic.special_order.can_complete_special_order(source.special_order)

    @has_access_to.register
    def _(self, source: MasterySource):
        return self.logic.skill.has_mastery(source.skill)

    @has_access_to.register
    def _(self, source: QuestSource):
        return self.logic.quest.can_complete_quest(source.quest)
