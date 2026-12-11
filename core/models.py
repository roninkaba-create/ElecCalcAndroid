"""Strongly typed domain models used by the calculation engine."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class Local:
    name: str
    length: float
    width: float
    height: float


@dataclass
class Receiver:
    name: str
    quantity: int = 1
    power_kw: float = 0.0
    power_factor: float = 1.0
    efficiency: float = 1.0
    utilization_factor: float = 1.0
    simultaneity_factor: float = 1.0
    reserve_factor: float = 1.0
    criticality: str = "Normal"
    nonlinear: bool = False


@dataclass
class Cable:
    name: str
    phases: int
    length_m: float
    section_mm2: float
    material: str = "Cu"
    insulation: str = "PVC"
    installation_mode: str = "C"
    soil: str = "normal"
    temperature_c: float = 30.0


@dataclass
class Depart:
    name: str
    receiver: Receiver
    cable: Cable
    breaker_rating_a: float = 0.0
    breaker_curve: str = "C"
    protection_type: str = "disjoncteur"
    breaker_reference: str = ""


@dataclass
class Project:
    name: str
    system_voltage_v: float = 400.0
    phase_voltage_v: float = 230.0
    frequency_hz: float = 50.0
    locals: List[Local] = field(default_factory=list)
    receivers: List[Receiver] = field(default_factory=list)
    departs: List[Depart] = field(default_factory=list)

