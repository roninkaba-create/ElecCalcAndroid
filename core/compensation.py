"""Reactive-energy compensation calculations."""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class CompensationResult:
    capacitor_kvar: float
    target_power_factor: float
    type: str
    anti_harmonic: bool
    message: str


def compensate(active_kw: float, current_pf: float, target_pf: float = 0.92,
               transformer_kva: float = 0.0, nonlinear: bool = False) -> CompensationResult:
    if not (0 < current_pf <= 1 and 0 < target_pf <= 1):
        raise ValueError("Power factors must be between zero and one")
    if active_kw < 0 or transformer_kva < 0:
        raise ValueError("Active power and transformer rating must be non-negative")
    tan1 = math.tan(math.acos(current_pf))
    tan2 = math.tan(math.acos(target_pf))
    qc = max(0.0, active_kw * (tan1 - tan2))
    compensation_type = "fixe" if transformer_kva <= 0 or qc <= 0.15 * transformer_kva else "automatique en gradins"
    return CompensationResult(
        qc,
        target_pf,
        compensation_type,
        nonlinear,
        "Recommandation: selfs anti-harmoniques" if nonlinear else "Pas d'avertissement harmonique",
    )
