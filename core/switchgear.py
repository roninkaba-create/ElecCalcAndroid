"""Protection and selectivity checks."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ProtectionCheck:
    thermal_ok: bool
    short_circuit_ok: bool
    selectivity_ok: bool
    message: str


def check_protection(ib_a: float, rating_a: float, iz_a: float,
                     magnetic_setting_a: float, icc_a: float,
                     downstream_magnetic_a: float = 0.0,
                     protection_type: str = "disjoncteur") -> ProtectionCheck:
    if protection_type not in ("disjoncteur", "fusible"):
        raise ValueError("Protection type must be disjoncteur or fusible")
    if min(ib_a, rating_a, iz_a, magnetic_setting_a, icc_a, downstream_magnetic_a) < 0:
        raise ValueError("Protection currents must be non-negative")
    if protection_type == "fusible":
        k3 = 1.31 if rating_a <= 10 else (1.21 if rating_a <= 25 else 1.10)
        thermal = rating_a >= ib_a and iz_a >= rating_a / k3
        short_circuit = True
    else:
        thermal = rating_a >= ib_a and rating_a <= iz_a
        short_circuit = magnetic_setting_a <= icc_a
    selectivity = downstream_magnetic_a <= magnetic_setting_a if downstream_magnetic_a else True
    message = "[OK]" if thermal and short_circuit and selectivity else "[ALERTE]"
    return ProtectionCheck(thermal, short_circuit, selectivity, message)
