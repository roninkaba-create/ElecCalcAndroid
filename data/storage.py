"""Local JSON project storage."""

import json
from dataclasses import asdict
from pathlib import Path

from core.models import Cable, Depart, Local, Project, Receiver


def project_path(filename: str) -> Path:
    file_path = Path(filename)
    if file_path.name != filename or file_path.suffix.lower() != ".json":
        raise ValueError("Project filename must be a plain .json filename")
    base = Path(__file__).resolve().parent.parent / "projects"
    base.mkdir(parents=True, exist_ok=True)
    return base / file_path.name


def save_project(project: Project, filename: str) -> Path:
    path = project_path(filename)
    path.write_text(json.dumps(asdict(project), ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load_project(filename: str) -> Project:
    path = project_path(filename)
    payload = json.loads(path.read_text(encoding="utf-8"))
    receivers = [Receiver(**row) for row in payload.get("receivers", [])]
    locals_ = [Local(**row) for row in payload.get("locals", [])]
    departs = []
    for row in payload.get("departs", []):
        departs.append(Depart(
            name=row["name"],
            receiver=Receiver(**row["receiver"]),
            cable=Cable(**row["cable"]),
            breaker_rating_a=row.get("breaker_rating_a", 0.0),
            breaker_curve=row.get("breaker_curve", "C"),
            protection_type=row.get("protection_type", "disjoncteur"),
            breaker_reference=row.get("breaker_reference", ""),
        ))
    return Project(
        name=payload["name"],
        system_voltage_v=payload.get("system_voltage_v", 400),
        phase_voltage_v=payload.get("phase_voltage_v", 230),
        frequency_hz=payload.get("frequency_hz", 50),
        locals=locals_,
        receivers=receivers,
        departs=departs,
    )


def mechanical_factory_example() -> Project:
    receivers = [
        Receiver("Tours", 4, 3, 0.82, 0.90, 0.75, 1.0),
        Receiver("Fraiseuses", 3, 3, 0.82, 0.90, 0.75, 1.0),
        Receiver("Raboteuses", 2, 5, 0.82, 0.90, 0.75, 1.0),
        Receiver("Perceuses", 2, 2, 0.82, 0.90, 0.75, 1.0),
        Receiver("Scie", 1, 5, 0.82, 0.90, 0.75, 1.0),
        Receiver("Moteurs", 6, 4, 0.82, 0.90, 0.75, 1.0),
        Receiver("Eclairage atelier", 50, 0.20, 0.86, 0.90, 1.0, 1.0, nonlinear=True),
        Receiver("Chauffage bureaux", 12, 2, 1.0, 1.0, 0.40, 1.0),
        Receiver("Eclairage bureaux", 24, 0.20, 0.86, 0.90, 1.0, 1.0, nonlinear=True),
        Receiver("Eclairage parking", 40, 0.20, 0.86, 0.90, 1.0, 1.0, nonlinear=True),
    ]
    return Project("Usine mecanique", 380, 220, 50, receivers=receivers)
