from typing import Type, TypeVar
from copy import deepcopy

from datapipelines import DataTransformer, PipelineContext

from ..core.championmastery import (
    ChampionMasteryData,
    ChampionMasteryListData,
    ChampionMastery,
    ChampionMasteries,
)
from ..dto.championmastery import ChampionMasteryDto, ChampionMasteryListDto

T = TypeVar("T")
F = TypeVar("F")


class ChampionMasteryTransformer(DataTransformer):
    @DataTransformer.dispatch
    def transform(
        self, target_type: Type[T], value: F, context: PipelineContext = None
    ) -> T:
        pass

    # Dto to Data

    @transform.register(ChampionMasteryDto, ChampionMasteryData)
    def champion_mastery_dto_to_data(
        self, value: ChampionMasteryDto, context: PipelineContext = None
    ) -> ChampionMasteryData:
        return ChampionMasteryData(**value)

    @transform.register(ChampionMasteryListDto, ChampionMasteryListData)
    def champion_mastery_list_dto_to_data(
        self, value: ChampionMasteryListDto, context: PipelineContext = None
    ) -> ChampionMasteryListData:
        data = deepcopy(value)
        for mastery in data["masteries"]:
            if "puuid" in data and "puuid" not in mastery:
                mastery["puuid"] = data["puuid"]
        data["masteries"] = [
            self.champion_mastery_dto_to_data(c) for c in data["masteries"]
        ]
        for c in data["masteries"]:
            c(region=data["region"])
        data = data["masteries"]
        kwargs = {"region": value["region"]}
        if "summonerId" in value:
            kwargs["summoner_id"] = value["summonerId"]
        if "puuid" in value:
            kwargs["puuid"] = value["puuid"]
        return ChampionMasteryListData(data, **kwargs)

    # Data to Core

    # @transform.register(ChampionMasteryData, ChampionMastery)
    def champion_mastery_data_to_core(
        self, value: ChampionMasteryData, context: PipelineContext = None
    ) -> ChampionMastery:
        return ChampionMastery.from_data(value)

    # @transform.register(ChampionMasteryListData, ChampionMasteries)
    def champion_mastery_list_data_to_core(
        self, value: ChampionMasteryListData, context: PipelineContext = None
    ) -> ChampionMasteries:
        if hasattr(value, "puuid"):
            from ..core.summoner import Summoner

            summoner = Summoner(puuid=value.puuid, region=value.region)
        else:
            summoner = value.summoner_id
        return ChampionMasteries.from_data(
            *[self.champion_mastery_data_to_core(cm) for cm in value],
            region=value.region,
            summoner=summoner
        )
