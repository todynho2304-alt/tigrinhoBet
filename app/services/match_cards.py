from __future__ import annotations

from datetime import datetime
from typing import Dict, List

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import models

DISCLAIMER = "Probabilidade não é garantia. Este conteúdo é apenas informativo e não constitui recomendação de aposta."


def _format_players(session: Session, team_id: int, league_id: int, season: str) -> List[dict]:
    rows = session.execute(
        select(models.Player, models.PlayerStats)
        .join(models.PlayerStats, models.PlayerStats.player_id == models.Player.id)
        .where(models.Player.team_id == team_id, models.PlayerStats.league_id == league_id)
    ).all()
    ranked = sorted(rows, key=lambda row: row[1].stats_json.get("minutes", 0), reverse=True)
    output = []
    for player, _stats in ranked[:5]:
        output.append(
            {
                "name": player.name,
                "position": player.position,
                "impact": player.id % 10 / 10,
                "status": "ok",
            }
        )
    return output


def build_match_card(session: Session, fixture: models.Fixture) -> Dict[str, object]:
    feature = session.execute(select(models.Feature).where(models.Feature.fixture_id == fixture.id)).scalar_one_or_none()
    prediction = session.execute(
        select(models.Prediction).where(models.Prediction.fixture_id == fixture.id)
    ).scalar_one_or_none()

    card = {
        "fixture_id": fixture.id,
        "league": fixture.league.name,
        "kickoff_at": fixture.kickoff_at.isoformat(),
        "teams": {
            "home": {"id": fixture.home_team_id, "name": fixture.home_team.name},
            "away": {"id": fixture.away_team_id, "name": fixture.away_team.name},
        },
        "key_stats": feature.feature_json if feature else {},
        "players": {
            "home": _format_players(session, fixture.home_team_id, fixture.league_id, fixture.season),
            "away": _format_players(session, fixture.away_team_id, fixture.league_id, fixture.season),
        },
        "probabilities": prediction.prob_json if prediction else {},
        "confidence": prediction.confidence if prediction else 0.0,
        "drivers": prediction.drivers_json if prediction else {},
        "disclaimer": DISCLAIMER,
        "generated_at": datetime.utcnow().isoformat(),
    }
    return card
