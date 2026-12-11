from core.models import Receiver
from core.power_balance import receiver_powers


def test_boucherot():
    result = receiver_powers([
        Receiver("Charge", 1, 10, 0.8, 1.0, 1.0, 1.0),
    ])
    assert round(result.active_kw, 2) == 10.0
    assert round(result.reactive_kvar, 2) == 7.5
    assert round(result.apparent_kva, 2) == 12.5
