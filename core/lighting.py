"""Lighting module using the utilance method."""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class LightingResult:
    useful_area_m2: float
    useful_height_m: float
    local_index: float
    maintenance_factor: float
    required_flux_lm: float
    luminaire_count: int
    spacing_check: bool
    uniformity_check: bool
    piei_kw: float
    paei_kw: float
    compliant: bool


def calculate_lighting(length_m: float, width_m: float, height_m: float,
                       useful_height_m: float, illuminance_lx: float,
                       utilance: float, maintenance_factor: float,
                       luminous_flux_lm: float, luminaire_power_kw: float,
                       has_door: bool = False, spacing_m: float = 0.0,
                       dm_m: float = 0.0, emin_lx: float = 0.0,
                       emoy_lx: float = 1.0, dpi_area_kw_m2: float = 0.0,
                       cm: float = 1.0, luminaire_efficiency: float = 1.0,
                       wall_distance_m: float = 0.0) -> LightingResult:
    """Calculate useful area, luminaire count, layout and energy thresholds."""
    if min(length_m, width_m, height_m, useful_height_m, illuminance_lx, utilance,
           maintenance_factor, luminous_flux_lm, luminaire_power_kw, dpi_area_kw_m2,
           cm, luminaire_efficiency) < 0:
        raise ValueError("Dimensions and lighting values must not be negative")
    dead_band = 0.7 if has_door else 0.5
    useful_length = max(0.0, length_m - 2 * dead_band)
    useful_width = max(0.0, width_m - 2 * dead_band)
    area = useful_length * useful_width
    h3 = height_m - useful_height_m
    if area <= 0 or h3 <= 0:
        raise ValueError("Useful area and useful height must be positive")
    index_k = area / ((useful_length + useful_width) * h3) if useful_length + useful_width else 0.0
    if utilance <= 0 or luminaire_efficiency <= 0 or luminous_flux_lm <= 0 or maintenance_factor <= 0:
        raise ValueError("Utilance, maintenance, luminaire efficiency and flux must be positive")
    flux = illuminance_lx * area * maintenance_factor / (luminaire_efficiency * utilance)
    count = math.ceil(flux / luminous_flux_lm)
    piei = count * luminaire_power_kw
    paei = dpi_area_kw_m2 * area * cm
    spacing_check = (spacing_m <= dm_m and wall_distance_m <= dm_m / 2) if dm_m > 0 else True
    uniformity = emin_lx / emoy_lx >= 0.67 if emoy_lx > 0 else False
    compliant = piei < paei and uniformity and spacing_check
    return LightingResult(area, h3, index_k, maintenance_factor, flux, count,
                          spacing_check, uniformity, piei, paei, compliant)
