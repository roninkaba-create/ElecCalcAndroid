"""TGBT and departure aggregate calculations."""

import math
from dataclasses import dataclass
from typing import Iterable

from .models import Receiver


@dataclass(frozen=True)
class TgbtBalance:
    brute_kw: float
    used_kw: float
    current_a: float


def calculate_tgbt(
    receivers: Iterable[Receiver],
    voltage_v: float = 400.0,
    power_factor: float = 1.0,
) -> TgbtBalance:
    """Sum installed and used active power, then estimate three-phase current."""
    if voltage_v <= 0 or not 0 < power_factor <= 1:
        raise ValueError("Voltage must be positive and power factor in (0, 1]")
    brute = 0.0
    used = 0.0
    for receiver in receivers:
        if receiver.quantity < 0 or receiver.power_kw < 0 or receiver.efficiency <= 0:
            raise ValueError("Receiver quantity/power must be non-negative and efficiency positive")
        if min(receiver.utilization_factor, receiver.simultaneity_factor, receiver.reserve_factor) < 0:
            raise ValueError("Demand factors must be non-negative")
        brute += receiver.quantity * receiver.power_kw
        used += (receiver.quantity * receiver.power_kw / receiver.efficiency
                 * receiver.utilization_factor * receiver.simultaneity_factor
                 * receiver.reserve_factor)
    current = used * 1000.0 / (math.sqrt(3) * voltage_v * power_factor)
    return TgbtBalance(brute, used, current)
