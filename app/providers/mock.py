from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from typing import Iterable, List

from app.providers.interfaces import (
    FixtureData,
    FixturesProvider,
    InjuryData,
    InjuriesProvider,
    LiveEventsProvider,
    OddsData,
    OddsProvider,
    PlayerStatsData,
    PlayerStatsProvider,
    TeamStatsData,
    TeamStatsProvider,
)


class MockProvider(
    FixturesProvider,
    TeamStatsProvider,
    PlayerStatsProvider,
    InjuriesProvider,
    OddsProvider,
    LiveEventsProvider,
):
    def __init__(self, seed: int = 42) -> None:
        self.random = random.Random(seed)

    def get_fixtures(self, date_range: Iterable[date], league_ids: List[str]) -> List[FixtureData]:
        fixtures: List[FixtureData] = []
        fixture_id = 1000
        for day in date_range:
            for league_id in league_ids:
                for idx in range(2):
                    kickoff = datetime.combine(day, datetime.min.time()) + timedelta(hours=14 + idx * 3)
                    fixtures.append(
                        FixtureData(
                            fixture_id=fixture_id,
                            league_id=league_id,
                            season="2025/2026",
                            kickoff_at=kickoff,
                            home_team=f"{league_id}_Home_{idx}",
                            away_team=f"{league_id}_Away_{idx}",
                            status="scheduled",
                        )
                    )
                    fixture_id += 1
        return fixtures

    def get_team_stats(self, team_names: List[str], league_id: str, season: str) -> List[TeamStatsData]:
        output: List[TeamStatsData] = []
        for team in team_names:
            stats = {
                "matches": 10,
                "goals_for": self.random.randint(8, 20),
                "goals_against": self.random.randint(5, 18),
                "wins": self.random.randint(3, 7),
                "draws": self.random.randint(1, 4),
                "losses": self.random.randint(1, 6),
                "home_goals_for": self.random.randint(4, 12),
                "away_goals_for": self.random.randint(4, 10),
                "recent_form": [self.random.randint(0, 3) for _ in range(5)],
            }
            output.append(
                TeamStatsData(
                    team_name=team,
                    league_id=league_id,
                    season=season,
                    as_of_date=datetime.utcnow(),
                    stats=stats,
                )
            )
        return output

    def get_player_stats(self, team_names: List[str], league_id: str, season: str) -> List[PlayerStatsData]:
        output: List[PlayerStatsData] = []
        for team in team_names:
            for idx in range(5):
                stats = {
                    "minutes": self.random.randint(400, 900),
                    "goals": self.random.randint(0, 10),
                    "assists": self.random.randint(0, 8),
                    "xg": round(self.random.random() * 5, 2),
                }
                output.append(
                    PlayerStatsData(
                        team_name=team,
                        player_name=f"{team}_Player_{idx}",
                        position=self.random.choice(["FW", "MF", "DF"]),
                        league_id=league_id,
                        season=season,
                        as_of_date=datetime.utcnow(),
                        stats=stats,
                    )
                )
        return output

    def get_injuries(self, fixture_ids: List[int]) -> List[InjuryData]:
        injuries: List[InjuryData] = []
        for fixture_id in fixture_ids:
            if self.random.random() < 0.3:
                injuries.append(
                    InjuryData(
                        fixture_id=fixture_id,
                        team_name=f"Team_{fixture_id}",
                        player_name=f"Player_{fixture_id}",
                        status="doubtful",
                        updated_at=datetime.utcnow(),
                    )
                )
        return injuries

    def get_odds(self, fixture_ids: List[int]) -> List[OddsData]:
        odds: List[OddsData] = []
        for fixture_id in fixture_ids:
            for selection, odd in [("home", 2.1), ("draw", 3.2), ("away", 3.5)]:
                odds.append(
                    OddsData(
                        fixture_id=fixture_id,
                        market="1X2",
                        bookmaker="mockbook",
                        selection=selection,
                        odd=odd + self.random.random() * 0.3,
                        captured_at=datetime.utcnow(),
                    )
                )
        return odds

    def get_live_fixtures(self, league_ids: List[str]) -> List[FixtureData]:
        now = datetime.utcnow()
        fixtures: List[FixtureData] = []
        fixture_id = 5000
        for league_id in league_ids:
            fixtures.append(
                FixtureData(
                    fixture_id=fixture_id,
                    league_id=league_id,
                    season="2025/2026",
                    kickoff_at=now,
                    home_team=f"{league_id}_Live_Home",
                    away_team=f"{league_id}_Live_Away",
                    status="live",
                )
            )
            fixture_id += 1
        return fixtures
