import pytest

from core.compensation import compensate
from core.transformer import select_transformer


def test_reactive_compensation_and_harmonic_warning():
    result = compensate(
        active_kw=100,
        current_pf=0.8,
        target_pf=0.92,
        transformer_kva=160,
        nonlinear=True,
    )
    assert result.capacitor_kvar > 0
    assert result.anti_harmonic
    assert "selfs" in result.message


def test_transformer_selection_uses_next_standard_rating():
    assert select_transformer(315).power_kva == 315
    assert select_transformer(316).power_kva == 400
    with pytest.raises(ValueError):
        select_transformer(2501)
