from core.models import Cable, Depart, Local, Project, Receiver
from data.storage import load_project, save_project


def test_project_storage_round_trip_includes_nested_models(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "data.storage.project_path",
        lambda filename: tmp_path / filename,
    )
    receiver = Receiver("Pompe", 2, 4, 0.9, 0.92, 0.8, 0.75, 1.1, "Essentielle", True)
    project = Project(
        "Usine",
        locals=[Local("Atelier", 20, 10, 5)],
        receivers=[receiver],
        departs=[Depart(
            "D1", receiver,
            Cable("C1", 3, 80, 16, material="Cu"),
            breaker_rating_a=40,
        )],
    )
    save_project(project, "usine.json")
    restored = load_project("usine.json")
    assert restored.name == project.name
    assert restored.locals == project.locals
    assert restored.receivers == project.receivers
    assert restored.departs == project.departs
