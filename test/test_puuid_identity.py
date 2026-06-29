from cassiopeia.core.championmastery import (
    ChampionMasteries,
    ChampionMastery,
    ChampionMasteryData,
)
from cassiopeia.core.summoner import Summoner, SummonerData
from cassiopeia.data import Platform
from cassiopeia.datastores import uniquekeys


PUUID = "p" * 78
OTHER_PUUID = "q" * 78


def test_loaded_summoner_without_legacy_ids_returns_none():
    summoner = Summoner.from_data(SummonerData(puuid=PUUID, region="NA"))

    assert summoner.id is None
    assert summoner.account_id is None
    assert summoner.id is None


def test_summoner_equality_prefers_puuid_then_legacy_ids():
    assert Summoner(puuid=PUUID, region="NA") == Summoner.from_data(
        SummonerData(puuid=PUUID, region="NA")
    )
    assert Summoner(puuid=PUUID, region="NA") != Summoner(
        puuid=OTHER_PUUID, region="NA"
    )
    assert Summoner(id="legacy-id", region="NA") == Summoner.from_data(
        SummonerData(id="legacy-id", region="NA")
    )
    assert Summoner(account_id="legacy-account", region="NA") == Summoner.from_data(
        SummonerData(accountId="legacy-account", region="NA")
    )


def test_champion_mastery_queries_accept_puuid_backed_summoners():
    summoner = Summoner(puuid=PUUID, region="NA")

    mastery_query = ChampionMastery.__get_query_from_kwargs__(
        summoner=summoner, champion=43, region="NA"
    )
    masteries_query = ChampionMasteries.__get_query_from_kwargs__(
        summoner=summoner, region="NA"
    )

    assert mastery_query["puuid"] == PUUID
    assert mastery_query["champion.id"] == 43
    assert "summoner.id" not in mastery_query
    assert masteries_query == {"region": "NA", "puuid": PUUID}


def test_champion_mastery_summoner_prefers_puuid():
    mastery = ChampionMastery.from_data(
        ChampionMasteryData(championId=43, puuid=PUUID, region="NA")
    )

    assert mastery.summoner.puuid == PUUID


def test_champion_mastery_cache_keys_accept_puuid_queries():
    mastery_keys = uniquekeys.for_champion_mastery_query(
        {"platform": Platform.north_america, "puuid": PUUID, "champion.id": 43}
    )
    masteries_keys = uniquekeys.for_champion_masteries_query(
        {"platform": Platform.north_america, "puuid": PUUID}
    )

    assert (Platform.north_america.value, PUUID, 43) in mastery_keys
    assert (Platform.north_america.value, PUUID) in masteries_keys
