from __future__ import annotations

from datetime import date, datetime
from typing import Iterable, List

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import LeagueConfig
from app.db import models
from app.providers.interfaces import FixtureData, FixturesProvider, PlayerStatsProvider, TeamStatsProvider


def sync_leagues_from_yaml(session: Session, leagues: List[LeagueConfig]) -> None:
    for league in leagues:
        existing = session.execute(
            select(models.League).where(models.League.provider_league_id == league.provider_league_id)
        ).scalar_one_or_none()
        if existing:
            existing.name = league.league_name
            existing.country = league.country
            existing.enabled = league.enabled
        else:
            session.add(
                models.League(
                    name=league.league_name,
                    country=league.country,
                    provider_league_id=str(league.provider_league_id),
                    enabled=league.enabled,
                )
            )
    session.commit()


def ensure_team(session: Session, name: str) -> models.Team:
    normalized = name.lower().strip()
    team = session.execute(select(models.Team).where(models.Team.normalized_name == normalized)).scalar_one_or_none()
    if team:
        return team
    team = models.Team(name=name, normalized_name=normalized)
    session.add(team)
    session.flush()
    return team


def upsert_fixtures(session: Session, fixtures_data: List[FixtureData]) -> List[models.Fixture]:
    output: List[models.Fixture] = []
    for fixture in fixtures_data:
        league = session.execute(
            select(models.League).where(models.League.provider_league_id == fixture.league_id)
        ).scalar_one()
        home_team = ensure_team(session, fixture.home_team)
        away_team = ensure_team(session, fixture.away_team)
        existing = session.execute(select(models.Fixture).where(models.Fixture.id == fixture.fixture_id)).scalar_one_or_none()
        if existing:
            existing.kickoff_at = fixture.kickoff_at
            existing.status = fixture.status
            output.append(existing)
        else:
            model = models.Fixture(
                id=fixture.fixture_id,
                league_id=league.id,
                season=fixture.season,
                kickoff_at=fixture.kickoff_at,
                home_team_id=home_team.id,
                away_team_id=away_team.id,
                status=fixture.status,
            )
            session.add(model)
            output.append(model)
    session.commit()
    return output


def ingest_fixtures(
    session: Session,
    provider: FixturesProvider,
    date_range: Iterable[date],
    league_ids: List[str],
) -> List[models.Fixture]:
    fixtures_data = provider.get_fixtures(date_range, league_ids)
    return upsert_fixtures(session, fixtures_data)


def ingest_team_stats(
    session: Session,
    provider: TeamStatsProvider,
    team_names: List[str],
    league_id: str,
    season: str,
) -> None:
    stats_data = provider.get_team_stats(team_names, league_id, season)
    for stats in stats_data:
        league = session.execute(
            select(models.League).where(models.League.provider_league_id == stats.league_id)
        ).scalar_one()
        team = ensure_team(session, stats.team_name)
        record = models.TeamStats(
            team_id=team.id,
            league_id=league.id,
            season=stats.season,
            as_of_date=stats.as_of_date,
            stats_json=stats.stats,
        )
        session.add(record)
    session.commit()


def ingest_player_stats(
    session: Session,
    provider: PlayerStatsProvider,
    team_names: List[str],
    league_id: str,
    season: str,
) -> None:
    stats_data = provider.get_player_stats(team_names, league_id, season)
    for stats in stats_data:
        league = session.execute(
            select(models.League).where(models.League.provider_league_id == stats.league_id)
        ).scalar_one()
        team = ensure_team(session, stats.team_name)
        player = session.execute(
            select(models.Player).where(models.Player.team_id == team.id, models.Player.name == stats.player_name)
        ).scalar_one_or_none()
        if not player:
            player = models.Player(team_id=team.id, name=stats.player_name, position=stats.position)
            session.add(player)
            session.flush()
        record = models.PlayerStats(
            player_id=player.id,
            league_id=league.id,
            season=stats.season,
            as_of_date=stats.as_of_date,
            stats_json=stats.stats,
        )
        session.add(record)
    session.commit()
