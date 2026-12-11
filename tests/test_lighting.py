import pytest

from core.lighting import calculate_lighting


def test_lighting_flux_and_uniformity():
    result = calculate_lighting(
        length_m=10, width_m=8, height_m=3.5, useful_height_m=0.8,
        illuminance_lx=500, utilance=0.6, maintenance_factor=0.8,
        luminous_flux_lm=4000, luminaire_power_kw=0.06,
        emin_lx=350, emoy_lx=500, dm_m=3.0, spacing_m=2.5,
        dpi_area_kw_m2=0.01,
    )
    assert result.required_flux_lm > 0
    assert result.luminaire_count > 0
    assert result.uniformity_check


def test_lighting_rejects_non_positive_useful_height():
    with pytest.raises(ValueError):
        calculate_lighting(
            length_m=10, width_m=8, height_m=3, useful_height_m=3,
            illuminance_lx=500, utilance=0.6, maintenance_factor=0.8,
            luminous_flux_lm=4000, luminaire_power_kw=0.06,
        )


def test_lighting_checks_distance_to_walls():
    result = calculate_lighting(
        length_m=10, width_m=8, height_m=3.5, useful_height_m=0.8,
        illuminance_lx=500, utilance=0.6, maintenance_factor=0.8,
        luminous_flux_lm=4000, luminaire_power_kw=0.06,
        emin_lx=350, emoy_lx=500, dm_m=3.0, spacing_m=2.5,
        wall_distance_m=2.0, dpi_area_kw_m2=0.01,
    )
    assert not result.spacing_check
