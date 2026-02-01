from __future__ import annotations

from datetime import date
from typing import Iterable, List

import httpx

from app.providers.interfaces import FixtureData, FixturesProvider, LiveEventsProvider


class ProviderSkeleton(FixturesProvider, LiveEventsProvider):
    """Skeleton to plug a real API provider using env vars."""

    def __init__(self, base_url: str, api_key: str) -> None:
        self.base_url = base_url
        self.api_key = api_key

    def get_fixtures(self, date_range: Iterable[date], league_ids: List[str]) -> List[FixtureData]:
        """Example showing how to call an external API. Replace with real endpoints."""
        headers = {"Authorization": f"Bearer {self.api_key}"}
        fixtures: List[FixtureData] = []
        with httpx.Client(timeout=10) as client:
            for day in date_range:
                response = client.get(
                    f"{self.base_url}/fixtures",
                    params={"date": day.isoformat(), "league_ids": ",".join(league_ids)},
                    headers=headers,
                )
                response.raise_for_status()
                payload = response.json()
                for item in payload.get("data", []):
                    fixtures.append(
                        FixtureData(
                            fixture_id=int(item["id"]),
                            league_id=str(item["league_id"]),
                            season=str(item["season"]),
                            kickoff_at=item["kickoff_at"],
                            home_team=item["home_team"],
                            away_team=item["away_team"],
                            status=item.get("status", "scheduled"),
                        )
                    )
        return fixtures

    def get_live_fixtures(self, league_ids: List[str]) -> List[FixtureData]:
        headers = {"Authorization": f"Bearer {self.api_key}"}
        fixtures: List[FixtureData] = []
        with httpx.Client(timeout=10) as client:
            response = client.get(
                f"{self.base_url}/fixtures/live",
                params={"league_ids": ",".join(league_ids)},
                headers=headers,
            )
            response.raise_for_status()
            payload = response.json()
            for item in payload.get("data", []):
                fixtures.append(
                    FixtureData(
                        fixture_id=int(item["id"]),
                        league_id=str(item["league_id"]),
                        season=str(item["season"]),
                        kickoff_at=item["kickoff_at"],
                        home_team=item["home_team"],
                        away_team=item["away_team"],
                        status=item.get("status", "live"),
                    )
                )
        return fixtures
