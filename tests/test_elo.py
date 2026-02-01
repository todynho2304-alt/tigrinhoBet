from app.utils.elo import EloConfig, update_elo


def test_elo_update():
    home, away = update_elo(1500, 1500, 1.0, EloConfig())
    assert home > 1500
    assert away < 1500
