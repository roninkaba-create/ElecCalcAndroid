from core.models import Receiver
from core.tgbt import calculate_tgbt


def test_tgbt_powers():
    result = calculate_tgbt([
        Receiver("Moteur", 2, 4, 0.82, 0.90, 0.75, 1.0),
    ])
    assert result.brute_kw == 8.0
    assert round(result.used_kw, 2) == 6.67
