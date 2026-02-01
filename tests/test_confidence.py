from app.utils.confidence import ConfidenceInputs, compute_confidence


def test_confidence_score_range():
    score = compute_confidence(
        ConfidenceInputs(
            data_completeness=1.0,
            sample_size=1.0,
            lineup_known=1.0,
            stability=1.0,
            odds_stability=1.0,
        )
    )
    assert 0.0 <= score <= 1.0
