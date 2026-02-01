from app.utils.poisson import score_matrix


def test_poisson_distribution_sums():
    matrix = score_matrix(1.4, 1.2, 6)
    total = sum(matrix.values())
    assert 0.95 < total <= 1.0
