from __future__ import annotations

import math
from typing import Dict, List, Tuple


def poisson_pmf(lmbda: float, k: int) -> float:
    return math.exp(-lmbda) * (lmbda ** k) / math.factorial(k)


def score_matrix(lambda_home: float, lambda_away: float, max_goals: int) -> Dict[Tuple[int, int], float]:
    matrix: Dict[Tuple[int, int], float] = {}
    for home_goals in range(max_goals + 1):
        for away_goals in range(max_goals + 1):
            matrix[(home_goals, away_goals)] = poisson_pmf(lambda_home, home_goals) * poisson_pmf(
                lambda_away, away_goals
            )
    return matrix


def top_scores(matrix: Dict[Tuple[int, int], float], top_n: int = 5) -> List[Dict[str, float]]:
    ranked = sorted(matrix.items(), key=lambda item: item[1], reverse=True)[:top_n]
    return [{"home": score[0][0], "away": score[0][1], "prob": score[1]} for score in ranked]


def aggregate_markets(matrix: Dict[Tuple[int, int], float], ou_lines: List[float]) -> Dict[str, float]:
    results = {"home": 0.0, "draw": 0.0, "away": 0.0, "btts": 0.0}
    for (home_goals, away_goals), prob in matrix.items():
        if home_goals > away_goals:
            results["home"] += prob
        elif home_goals == away_goals:
            results["draw"] += prob
        else:
            results["away"] += prob
        if home_goals > 0 and away_goals > 0:
            results["btts"] += prob
    for line in ou_lines:
        key_over = f"over_{line}"
        key_under = f"under_{line}"
        over_prob = sum(prob for (h, a), prob in matrix.items() if h + a > line)
        results[key_over] = over_prob
        results[key_under] = 1.0 - over_prob
    return results

