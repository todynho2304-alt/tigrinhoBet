from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ConfidenceInputs:
    data_completeness: float
    sample_size: float
    lineup_known: float
    stability: float
    odds_stability: float


def compute_confidence(inputs: ConfidenceInputs) -> float:
    raw = (
        0.3 * inputs.data_completeness
        + 0.25 * inputs.sample_size
        + 0.2 * inputs.lineup_known
        + 0.15 * inputs.stability
        + 0.1 * inputs.odds_stability
    )
    return max(0.0, min(1.0, raw))

