"""HTA/BT transformer selection."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict


@dataclass(frozen=True)
class TransformerSelection:
    power_kva: float
    u_cc_percent: float
    rtr_percent: float
    xtr_percent: float
    technology: str
    coupling: str


def select_transformer(apparent_kva: float, technology: str = "sec",
                       coupling: str = "Dyn11") -> TransformerSelection:
    if apparent_kva < 0:
        raise ValueError("Apparent power must be non-negative")
    if technology.lower() not in ("sec", "huile", "oil"):
        raise ValueError("Technology must be dry or oil-immersed")
    path = Path(__file__).resolve().parent.parent / "data" / "transformers_catalog.json"
    with path.open("r", encoding="utf-8") as handle:
        catalog = json.load(handle)
    item = next((row for row in catalog if row["power_kva"] >= apparent_kva), catalog[-1])
    if apparent_kva > catalog[-1]["power_kva"]:
        raise ValueError("Load exceeds the largest standard transformer in the catalog")
    return TransformerSelection(
        float(item["power_kva"]), float(item["u_cc_percent"]),
        float(item["rtr_percent"]), float(item["xtr_percent"]),
        technology, coupling,
    )
