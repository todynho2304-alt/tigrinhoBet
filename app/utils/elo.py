from __future__ import annotations

from dataclasses import dataclass


@dataclass
class EloConfig:
    k_factor: float = 20.0
    home_advantage: float = 60.0


def expected_score(home_rating: float, away_rating: float, config: EloConfig) -> float:
    return 1.0 / (1.0 + 10 ** ((away_rating - (home_rating + config.home_advantage)) / 400))


def update_elo(home_rating: float, away_rating: float, home_score: float, config: EloConfig) -> tuple[float, float]:
    expected_home = expected_score(home_rating, away_rating, config)
    expected_away = 1.0 - expected_home
    new_home = home_rating + config.k_factor * (home_score - expected_home)
    new_away = away_rating + config.k_factor * ((1.0 - home_score) - expected_away)
    return new_home, new_away

