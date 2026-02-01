from __future__ import annotations

from datetime import datetime
from typing import Dict

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import models


def compute_features_for_fixture(session: Session, fixture: models.Fixture) -> Dict[str, object]:
    home_stats = session.execute(
        select(models.TeamStats)
        .where(models.TeamStats.team_id == fixture.home_team_id, models.TeamStats.league_id == fixture.league_id)
        .order_by(models.TeamStats.as_of_date.desc())
    ).scalars().first()
    away_stats = session.execute(
        select(models.TeamStats)
        .where(models.TeamStats.team_id == fixture.away_team_id, models.TeamStats.league_id == fixture.league_id)
        .order_by(models.TeamStats.as_of_date.desc())
    ).scalars().first()

    def summarize(stats: models.TeamStats | None) -> Dict[str, object]:
        if not stats:
            return {"matches": 0, "goals_for": 0, "goals_against": 0, "recent_form": []}
        payload = stats.stats_json
        return {
            "matches": payload.get("matches", 0),
            "goals_for": payload.get("goals_for", 0),
            "goals_against": payload.get("goals_against", 0),
            "recent_form": payload.get("recent_form", []),
            "home_goals_for": payload.get("home_goals_for", 0),
            "away_goals_for": payload.get("away_goals_for", 0),
        }

    feature = {
        "home": summarize(home_stats),
        "away": summarize(away_stats),
        "computed_at": datetime.utcnow().isoformat(),
        "flags": {
            "missing_data": home_stats is None or away_stats is None,
            "low_sample": (home_stats and home_stats.stats_json.get("matches", 0) < 5)
            or (away_stats and away_stats.stats_json.get("matches", 0) < 5),
            "lineup_unknown": True,
        },
    }
    return feature


def upsert_feature(session: Session, fixture: models.Fixture, feature_json: Dict[str, object]) -> None:
    existing = session.execute(select(models.Feature).where(models.Feature.fixture_id == fixture.id)).scalar_one_or_none()
    if existing:
        existing.feature_json = feature_json
        existing.computed_at = datetime.utcnow()
    else:
        session.add(models.Feature(fixture_id=fixture.id, computed_at=datetime.utcnow(), feature_json=feature_json))
    session.commit()

