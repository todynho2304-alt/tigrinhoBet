from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Iterable, List, Protocol


@dataclass
class FixtureData:
    fixture_id: int
    league_id: str
    season: str
    kickoff_at: datetime
    home_team: str
    away_team: str
    status: str


@dataclass
class TeamStatsData:
    team_name: str
    league_id: str
    season: str
    as_of_date: datetime
    stats: dict


@dataclass
class PlayerStatsData:
    team_name: str
    player_name: str
    position: str
    league_id: str
    season: str
    as_of_date: datetime
    stats: dict


@dataclass
class InjuryData:
    fixture_id: int
    team_name: str
    player_name: str
    status: str
    updated_at: datetime


@dataclass
class OddsData:
    fixture_id: int
    market: str
    bookmaker: str
    selection: str
    odd: float
    captured_at: datetime


class FixturesProvider(Protocol):
    def get_fixtures(self, date_range: Iterable[date], league_ids: List[str]) -> List[FixtureData]:
        raise NotImplementedError


class TeamStatsProvider(Protocol):
    def get_team_stats(self, team_names: List[str], league_id: str, season: str) -> List[TeamStatsData]:
        raise NotImplementedError


class PlayerStatsProvider(Protocol):
    def get_player_stats(self, team_names: List[str], league_id: str, season: str) -> List[PlayerStatsData]:
        raise NotImplementedError


class InjuriesProvider(Protocol):
    def get_injuries(self, fixture_ids: List[int]) -> List[InjuryData]:
        raise NotImplementedError


class OddsProvider(Protocol):
    def get_odds(self, fixture_ids: List[int]) -> List[OddsData]:
        raise NotImplementedError


class LiveEventsProvider(Protocol):
    def get_live_fixtures(self, league_ids: List[str]) -> List[FixtureData]:
        raise NotImplementedError
