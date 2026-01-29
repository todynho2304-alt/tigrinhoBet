from __future__ import annotations

from datetime import datetime
from typing import Dict, List

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import models
from app.utils.confidence import ConfidenceInputs, compute_confidence
from app.utils.elo import EloConfig
from app.utils.poisson import aggregate_markets, score_matrix, top_scores


MODEL_VERSION = "v1.0"


def estimate_lambda(stats: dict, fallback: float = 1.2) -> float:
    matches = stats.get("matches", 0)
    if matches <= 0:
        return fallback
    return max(0.2, stats.get("goals_for", 0) / matches)


def compute_elo_diff(home_stats: dict, away_stats: dict) -> float:
    home_points = home_stats.get("wins", 0) * 3 + home_stats.get("draws", 0)
    away_points = away_stats.get("wins", 0) * 3 + away_stats.get("draws", 0)
    return (home_points - away_points) * 5


def build_prediction(
    fixture: models.Fixture,
    feature: models.Feature,
    max_goals: int,
    ou_lines: List[float],
) -> Dict[str, object]:
    home_stats = feature.feature_json.get("home", {})
    away_stats = feature.feature_json.get("away", {})

    base_home = estimate_lambda(home_stats)
    base_away = estimate_lambda(away_stats)
    elo_adjust = compute_elo_diff(home_stats, away_stats) / 100

    lambda_home = max(0.2, base_home + 0.1 * elo_adjust)
    lambda_away = max(0.2, base_away - 0.1 * elo_adjust)

    matrix = score_matrix(lambda_home, lambda_away, max_goals)
    markets = aggregate_markets(matrix, ou_lines)
    top_scores_list = top_scores(matrix, top_n=5)

    confidence = compute_confidence(
        ConfidenceInputs(
            data_completeness=0.8 if not feature.feature_json.get("flags", {}).get("missing_data") else 0.4,
            sample_size=0.7,
            lineup_known=0.4,
            stability=0.6,
            odds_stability=0.5,
        )
    )

    drivers = {
        "elo_diff": elo_adjust,
        "home_attack": base_home,
        "away_attack": base_away,
        "missing_data": feature.feature_json.get("flags", {}).get("missing_data", False),
    }

    return {
        "fixture_id": fixture.id,
        "model_version": MODEL_VERSION,
        "created_at": datetime.utcnow().isoformat(),
        "probabilities": {
            "1x2": {"home": markets["home"], "draw": markets["draw"], "away": markets["away"]},
            "btts": markets["btts"],
            "ou": {line: {"over": markets[f"over_{line}"], "under": markets[f"under_{line}"]} for line in ou_lines},
            "top_scores": top_scores_list,
        },
        "confidence": confidence,
        "drivers": drivers,
        "elo": {
            "home": 1500 + elo_adjust * 10 + EloConfig().home_advantage,
            "away": 1500 - elo_adjust * 10,
        },
    }


def upsert_prediction(session: Session, prediction: Dict[str, object]) -> models.Prediction:
    fixture_id = int(prediction["fixture_id"])
    existing = session.execute(
        select(models.Prediction).where(models.Prediction.fixture_id == fixture_id)
    ).scalar_one_or_none()
    if existing:
        existing.prob_json = prediction["probabilities"]
        existing.confidence = float(prediction["confidence"])
        existing.created_at = datetime.utcnow()
        existing.drivers_json = prediction["drivers"]
        session.commit()
        return existing
    record = models.Prediction(
        fixture_id=fixture_id,
        model_version=str(prediction["model_version"]),
        created_at=datetime.utcnow(),
        prob_json=prediction["probabilities"],
        confidence=float(prediction["confidence"]),
        drivers_json=prediction["drivers"],
    )
    session.add(record)
    session.commit()
    return record

