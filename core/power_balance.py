"""Global active, reactive and apparent power balance."""

from dataclasses import dataclass
import math
from typing import Iterable

from .models import Receiver


@dataclass(frozen=True)
class PowerBalance:
    active_kw: float
    reactive_kvar: float
    apparent_kva: float
    power_factor: float


def receiver_powers(receivers: Iterable[Receiver]) -> PowerBalance:
    active = 0.0
    reactive = 0.0
    for receiver in receivers:
        if receiver.quantity < 0 or receiver.power_kw < 0:
            raise ValueError("Receiver quantity and power must be non-negative")
        if receiver.efficiency <= 0 or not 0 < receiver.power_factor <= 1:
            raise ValueError("Receiver efficiency must be positive and power factor in (0, 1]")
        if min(receiver.utilization_factor, receiver.simultaneity_factor, receiver.reserve_factor) < 0:
            raise ValueError("Demand factors must be non-negative")
        p = receiver.quantity * receiver.power_kw
        p_installed = p / receiver.efficiency
        p_used = p_installed * receiver.utilization_factor * receiver.simultaneity_factor * receiver.reserve_factor
        active += p_used
        reactive += p_used * math.tan(math.acos(receiver.power_factor))
    apparent = math.sqrt(active * active + reactive * reactive)
    pf = active / apparent if apparent else 1.0
    return PowerBalance(active, reactive, apparent, pf)


def boucherot(active_kw: float, reactive_kvar: float) -> PowerBalance:
    if active_kw < 0 or reactive_kvar < 0:
        raise ValueError("Active and reactive powers must be non-negative")
    apparent = math.sqrt(active_kw * active_kw + reactive_kvar * reactive_kvar)
    pf = active_kw / apparent if apparent else 1.0
    return PowerBalance(active_kw, reactive_kvar, apparent, pf)
