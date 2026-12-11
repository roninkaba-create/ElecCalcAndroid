"""Cable sizing and protection calculations according to UTE C 15-105."""

from dataclasses import dataclass
import json
import math
from pathlib import Path
from typing import Optional


RHO_CU = 0.0225
RHO_AL = 0.036
DELTA = 0.08e-3


def _base_ampacity(section: float, material: str, abacus: dict) -> float:
    key = material.lower()
    if key in ("cu", "copper", "cuivre"):
        ampacity_table = abacus["screening_base_ampacity_cu_a"]
    elif key in ("al", "aluminium", "aluminum"):
        ampacity_table = abacus["screening_base_ampacity_al_a"]
    else:
        raise ValueError("Material must be copper or aluminium")
    return float(ampacity_table[str(section)])


@dataclass(frozen=True)
class CableSizingResult:
    """Cable sizing outputs; compliance is limited to the configured screening rules."""

    ib_a: float
    iz_a: float
    section_mm2: float
    neutral_section_mm2: float
    pe_section_mm2: float
    voltage_drop_v: float
    voltage_drop_percent: float
    voltage_drop_limit_percent: float
    compliant: bool
    message: str


def _data_path() -> Path:
    return Path(__file__).resolve().parent.parent / "data" / "abacus_cables.json"


def motor_demand_factor(power_kw: float) -> float:
    """Return factor a for conventional motor demand."""
    if power_kw < 0:
        raise ValueError("Motor power must be non-negative")
    if power_kw <= 3:
        return 2.0
    if power_kw <= 40:
        return 1.5
    return 1.2


def calculate_ib(
    power_kw: float,
    voltage_v: float,
    power_factor: float = 1.0,
    efficiency: float = 1.0,
    phases: int = 3,
    factor_a: Optional[float] = None,
    factor_b: float = 1.0,
    factor_c: float = 1.0,
    factor_d: float = 1.0,
    factor_e: Optional[float] = None,
) -> float:
    """Calculate employment current I_B from active power and demand factors."""
    if voltage_v <= 0 or efficiency <= 0 or not 0 < power_factor <= 1 or power_kw < 0:
        raise ValueError("Power must be non-negative, voltage/efficiency positive and cos phi in (0, 1]")
    if phases not in (1, 3):
        raise ValueError("phases must be 1 or 3")
    a = factor_a if factor_a is not None else max(1.0, 1.0 / (efficiency * power_factor))
    e = factor_e if factor_e is not None else (
        1000.0 / voltage_v if phases == 1 else 1000.0 / (math.sqrt(3) * voltage_v)
    )
    if min(a, factor_b, factor_c, factor_d, e) < 0:
        raise ValueError("Demand and conversion factors must be non-negative")
    return a * factor_b * factor_c * factor_d * e * power_kw


def calculate_section(
    ib_a: float,
    factors: float,
    material: str = "Cu",
    protection_rating_a: Optional[float] = None,
    protection_type: str = "disjoncteur",
) -> tuple[float, float]:
    """Select the smallest standard section whose admissible current exceeds I_B."""
    if ib_a < 0 or factors <= 0:
        raise ValueError("Current must be non-negative and correction factors positive")
    if protection_type not in ("disjoncteur", "fusible"):
        raise ValueError("Protection type must be disjoncteur or fusible")
    if protection_rating_a is not None and protection_rating_a <= 0:
        raise ValueError("Protection rating must be positive")
    with _data_path().open("r", encoding="utf-8") as handle:
        abacus = json.load(handle)
    material_key = material.lower()
    if material_key not in ("cu", "copper", "cuivre", "al", "aluminium", "aluminum"):
        raise ValueError("Material must be copper or aluminium")
    sections = abacus["copper_sections"] if material_key in ("cu", "copper", "cuivre") else abacus["aluminium_sections"]
    for section in sections:
        iz = _base_ampacity(section, material, abacus) * factors
        if protection_rating_a is None:
            if iz >= ib_a:
                return section, iz
            continue
        if protection_type == "fusible":
            k3 = 1.31 if protection_rating_a <= 10 else (1.21 if protection_rating_a <= 25 else 1.10)
            meets_fuse_rule = iz >= protection_rating_a / k3
            meets_load_rule = ib_a <= protection_rating_a
            if meets_fuse_rule and meets_load_rule:
                return section, iz
        elif ib_a <= protection_rating_a <= iz:
            return section, iz
    raise ValueError("No standard cable section covers the required current")


def neutral_section(section_phase_mm2: float) -> float:
    return section_phase_mm2 if section_phase_mm2 < 25 else section_phase_mm2 * 0.5


def pe_section(section_phase_mm2: float) -> float:
    return section_phase_mm2 / 2


def voltage_drop(
    ib_a: float,
    length_m: float,
    section_mm2: float,
    phase_voltage_v: float,
    power_factor: float = 1.0,
    phases: int = 3,
    material: str = "Cu",
) -> tuple[float, float]:
    """Calculate voltage drop and relative voltage drop."""
    if length_m < 0 or section_mm2 <= 0 or phase_voltage_v <= 0:
        raise ValueError("Length, section and phase voltage must be positive")
    if ib_a < 0 or not 0 <= power_factor <= 1 or phases not in (1, 3):
        raise ValueError("Current must be non-negative, power factor in [0, 1], phases 1 or 3")
    material_key = material.lower()
    if material_key not in ("cu", "copper", "cuivre", "al", "aluminium", "aluminum"):
        raise ValueError("Material must be copper or aluminium")
    rho = RHO_CU if material_key in ("cu", "copper", "cuivre") else RHO_AL
    sin_phi = math.sqrt(max(0.0, 1.0 - power_factor * power_factor))
    du = rho * length_m / section_mm2 * power_factor + DELTA * length_m * sin_phi
    du *= ib_a
    if phases == 1:
        du *= 2
    percent = 100.0 * du / phase_voltage_v
    return du, percent


def auto_size_voltage_drop(
    ib_a: float,
    length_m: float,
    phase_voltage_v: float,
    power_factor: float,
    phases: int,
    max_percent: float,
    material: str = "Cu",
) -> tuple[float, float, float]:
    """Increase the section until the voltage-drop limit is met."""
    with _data_path().open("r", encoding="utf-8") as handle:
        abacus = json.load(handle)
    sections = abacus["copper_sections"] if material.lower() in ("cu", "copper", "cuivre") else abacus["aluminium_sections"]
    for section in sections:
        du, percent = voltage_drop(ib_a, length_m, section, phase_voltage_v, power_factor, phases, material)
        if percent <= max_percent:
            return section, du, percent
    raise ValueError("No standard section meets the voltage-drop limit")


def voltage_drop_limit(is_private_substation: bool, lighting: bool, length_m: float) -> float:
    """Return the Tableau 18 limit, including the permitted 100 m allowance."""
    if length_m < 0:
        raise ValueError("Cable length must be non-negative")
    if is_private_substation:
        limit = 6.0 if lighting else 8.0
    else:
        limit = 3.0 if lighting else 5.0
    additional = max(0.0, (length_m - 100.0) * 0.005)
    return min(limit + additional, limit + 0.5)


def size_cable(
    power_kw: float,
    voltage_v: float,
    phase_voltage_v: float,
    phases: int,
    length_m: float,
    power_factor: float,
    efficiency: float,
    correction_factor: float = 1.0,
    material: str = "Cu",
    protection_rating_a: Optional[float] = None,
    protection_type: str = "disjoncteur",
    maximum_drop_percent: float = 5.0,
    factor_a: Optional[float] = None,
    factor_b: float = 1.0,
    factor_c: float = 1.0,
    factor_d: float = 1.0,
) -> CableSizingResult:
    """Select a section meeting the configured current and voltage-drop thresholds.

    Ampacity values are screening estimates; the relevant installation table
    and protective-device coordination must be verified for the actual site.
    """
    ib = calculate_ib(
        power_kw, voltage_v, power_factor, efficiency, phases, factor_a,
        factor_b, factor_c, factor_d,
    )
    min_section, _ = calculate_section(
        ib, correction_factor, material, protection_rating_a, protection_type,
    )
    with _data_path().open("r", encoding="utf-8") as handle:
        abacus = json.load(handle)
    material_key = material.lower()
    sections = abacus["copper_sections"] if material_key in ("cu", "copper", "cuivre") else abacus["aluminium_sections"]
    chosen = None
    for section in sections:
        if section < min_section:
            continue
        du, drop = voltage_drop(
            ib, length_m, section, phase_voltage_v, power_factor, phases, material,
        )
        if drop <= maximum_drop_percent:
            chosen = (section, du, drop)
            break
    if chosen is None:
        raise ValueError("No standard section meets both ampacity and voltage-drop limits")
    section, du, drop = chosen
    iz = _base_ampacity(section, material, abacus) * correction_factor
    if protection_type == "fusible" and protection_rating_a is not None:
        k3 = 1.31 if protection_rating_a <= 10 else (1.21 if protection_rating_a <= 25 else 1.10)
        compliant_thermal = ib <= protection_rating_a and iz >= protection_rating_a / k3
    elif protection_rating_a is not None:
        compliant_thermal = ib <= protection_rating_a <= iz
    else:
        compliant_thermal = iz >= ib
    compliant_drop = drop <= maximum_drop_percent
    compliant = compliant_thermal and compliant_drop
    message = (
        "Seuils indicatifs satisfaits" if compliant
        else "Un ou plusieurs seuils indicatifs ne sont pas satisfaits"
    )
    return CableSizingResult(
        ib_a=ib,
        iz_a=iz,
        section_mm2=section,
        neutral_section_mm2=neutral_section(section),
        pe_section_mm2=pe_section(section),
        voltage_drop_v=du,
        voltage_drop_percent=drop,
        voltage_drop_limit_percent=maximum_drop_percent,
        compliant=compliant,
        message=message,
    )


def short_circuit_current(
    phase_voltage_v: float,
    length_m: float,
    section_mm2: float,
    transformer_kva: float,
    u_cc_percent: float,
    source_scc_mva: float = 100.0,
    material: str = "Cu",
) -> float:
    """Estimate three-phase short-circuit current from upstream impedances."""
    if min(phase_voltage_v, section_mm2, transformer_kva, u_cc_percent, source_scc_mva) <= 0 or length_m < 0:
        raise ValueError("Voltage, section, transformer and source values must be positive")
    fc = 1.05
    zq = ((fc * phase_voltage_v) ** 2) / (3.0 * source_scc_mva * 1_000_000.0)
    ztr = ((fc * phase_voltage_v) ** 2) / (3.0 * transformer_kva * 1000.0) * (u_cc_percent / 100.0)
    material_key = material.lower()
    if material_key not in ("cu", "copper", "cuivre", "al", "aluminium", "aluminum"):
        raise ValueError("Material must be copper or aluminium")
    rho = RHO_CU if material_key in ("cu", "copper", "cuivre") else RHO_AL
    cable_r = rho * length_m / section_mm2
    cable_x = 0.11e-3 * length_m if section_mm2 >= 50 else 0.08e-3 * length_m
    rt = cable_r
    xt = zq + ztr + cable_x
    return fc * phase_voltage_v / (math.sqrt(3) * math.sqrt(rt * rt + xt * xt))


def maximum_protected_length(
    phase_voltage_v: float,
    section_mm2: float,
    protection_rating_a: float,
    protection_type: str = "disjoncteur",
    scheme: str = "TN",
    material: str = "Cu",
    breaker_curve: str = "C",
) -> float:
    """Estimate TN maximum length using a simplified fault-loop criterion."""
    if phase_voltage_v <= 0 or section_mm2 <= 0 or protection_rating_a <= 0:
        raise ValueError("Voltage, section and protection rating must be positive")
    if scheme.upper() != "TN":
        raise ValueError("This simplified length estimate supports TN systems only")
    material_key = material.lower()
    if material_key not in ("cu", "copper", "cuivre", "al", "aluminium", "aluminum"):
        raise ValueError("Material must be copper or aluminium")
    rho = RHO_CU if material_key in ("cu", "copper", "cuivre") else RHO_AL
    if protection_type == "fusible":
        trip_multiple = 5.0
    else:
        trip_multiple = {"B": 5.0, "C": 10.0, "D": 20.0}.get(breaker_curve.upper())
        if trip_multiple is None:
            raise ValueError("Breaker curve must be B, C or D")
    phase_to_pe_ratio = 2.0
    return (
        0.8 * phase_voltage_v * section_mm2
        / (rho * protection_rating_a * trip_multiple * (1 + phase_to_pe_ratio))
    )

