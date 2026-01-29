from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import ConfigBundle
from app.db import models
from app.providers.factory import build_provider
from app.services.features import compute_features_for_fixture, upsert_feature
from app.services.ingestion import ingest_fixtures, ingest_player_stats, ingest_team_stats, sync_leagues_from_yaml
from app.services.match_cards import build_match_card
from app.services.predictions import build_prediction, upsert_prediction
from app.services.live_updates import refresh_live_fixtures


MODEL_MAX_GOALS = 6


def run_daily_jobs(session: Session, config: ConfigBundle) -> None:
    provider = build_provider(config.settings)
    sync_leagues_from_yaml(session, config.leagues)
    league_ids = [league.provider_league_id for league in config.leagues if league.enabled]
    fixtures = ingest_fixtures(session, provider, [date.today()], league_ids)

    for fixture in fixtures:
        teams = [fixture.home_team.name, fixture.away_team.name]
        ingest_team_stats(session, provider, teams, fixture.league.provider_league_id, fixture.season)
        ingest_player_stats(session, provider, teams, fixture.league.provider_league_id, fixture.season)
        feature_json = compute_features_for_fixture(session, fixture)
        upsert_feature(session, fixture, feature_json)
        feature = session.execute(select(models.Feature).where(models.Feature.fixture_id == fixture.id)).scalar_one()
        prediction_payload = build_prediction(
            fixture,
            feature,
            max_goals=config.global_config.max_goals_poisson,
            ou_lines=config.global_config.ou_lines,
        )
        upsert_prediction(session, prediction_payload)

    for fixture in fixtures:
        build_match_card(session, fixture)


def run_live_refresh(session: Session, config: ConfigBundle) -> int:
    provider = build_provider(config.settings)
    league_ids = [league.provider_league_id for league in config.leagues if league.enabled]
    return refresh_live_fixtures(session, provider, league_ids)
