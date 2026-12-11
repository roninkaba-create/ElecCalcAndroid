import pytest

from core.cables import (
    calculate_ib,
    calculate_section,
    maximum_protected_length,
    short_circuit_current,
    size_cable,
    voltage_drop,
)


def test_c2_employment_current():
    ib = calculate_ib(
        power_kw=12.0,
        voltage_v=400,
        power_factor=0.90,
        efficiency=0.90,
        phases=3,
        factor_a=1.977,
        factor_b=0.75,
        factor_c=1.0,
        factor_d=1.0,
    )
    assert round(ib, 2) == 25.68


def test_triphased_voltage_drop_example():
    du, percent = voltage_drop(
        ib_a=100,
        length_m=100,
        section_mm2=25,
        phase_voltage_v=220,
        power_factor=0.80,
        phases=3,
    )
    assert round(du, 2) == 7.68
    assert round(percent, 2) == 3.49


def test_section_selection():
    section, iz = calculate_section(25.68, factors=1.0)
    assert section == 6
    assert iz >= 25.68


def test_c1_course_example_with_its_correction_factor():
    section, iz = calculate_section(59, factors=1.7)
    assert section == 10
    assert iz >= 59


def test_fuse_section_obeys_iz_greater_than_in_over_k3():
    section, iz = calculate_section(
        ib_a=8, factors=1.0, protection_rating_a=10, protection_type="fusible",
    )
    assert section == 1.5
    assert iz >= 10 / 1.31


def test_integrated_cable_sizing_meets_current_and_voltage_drop_limits():
    result = size_cable(
        power_kw=12, voltage_v=400, phase_voltage_v=230, phases=3,
        length_m=100, power_factor=0.9, efficiency=0.9,
        factor_b=0.75, protection_rating_a=32,
        maximum_drop_percent=5,
    )
    assert result.ib_a < 32 <= result.iz_a
    assert result.voltage_drop_percent <= 5
    assert result.section_mm2 >= 6
    assert result.compliant


def test_short_circuit_current_decreases_with_cable_length():
    at_start = short_circuit_current(400, 0, 25, 630, 5)
    at_end = short_circuit_current(400, 100, 25, 630, 5)
    assert at_start > at_end > 0


def test_maximum_protected_length_uses_curve_and_rejects_it_system():
    curve_b = maximum_protected_length(230, 10, 32, breaker_curve="B")
    curve_c = maximum_protected_length(230, 10, 32, breaker_curve="C")
    assert curve_b == 2 * curve_c
    with pytest.raises(ValueError):
        maximum_protected_length(230, 10, 32, scheme="IT")


def test_invalid_power_factor_is_rejected():
    with pytest.raises(ValueError):
        calculate_ib(1, 400, power_factor=0)
