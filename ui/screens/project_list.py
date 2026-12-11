"""Project details, receiver editing and local JSON storage."""

from kivy.uix.button import Button
from kivy.uix.label import Label

from core.models import Cable, Depart, Local, Project, Receiver
from data.storage import load_project, save_project
from ui.widgets.form_screen import FormScreen


class ProjectListScreen(FormScreen):
    def __init__(self, project=None, **kwargs):
        self.project = project or Project("Nouveau projet")
        fields = (
            ("project_name", "Nom du projet", self.project.name),
            ("voltage", "Tension composee (V)", self.project.system_voltage_v),
            ("phase_voltage", "Tension simple (V)", self.project.phase_voltage_v),
            ("frequency", "Frequence (Hz)", self.project.frequency_hz),
            ("filename", "Fichier de sauvegarde (.json)", "usine_mecanique.json"),
            ("receiver_name", "Recepteur", "Moteur"),
            ("quantity", "Quantite", 1),
            ("power", "Puissance unitaire (kW)", 1.0),
            ("power_factor", "Facteur de puissance cos phi", 0.9),
            ("efficiency", "Rendement eta (0 a 1)", 0.9),
            ("utilization", "Facteur Ku", 1.0),
            ("simultaneity", "Facteur Ks", 1.0),
            ("reserve", "Facteur de reserve", 1.0),
            ("criticality", "Criticite (Normal/Essentielle/Sensible)", "Normal"),
            ("nonlinear", "Charge non lineaire (oui/non)", "non"),
            ("breaker_reference", "Reference disjoncteur", "A9N18375"),
            ("breaker_rating", "Calibre disjoncteur (A)", 32.0),
            ("breaker_curve", "Courbe disjoncteur (B/C/D)", "C"),
            ("protection_type", "Protection (disjoncteur/fusible)", "disjoncteur"),
            ("cable_phases", "Phases du depart (1/3)", 3),
            ("cable_length", "Longueur du depart (m)", 30.0),
            ("cable_section", "Section du cable (mm2)", 6.0),
            ("cable_material", "Materiau du cable (Cu/Al)", "Cu"),
            ("installation_mode", "Mode de pose (B/C/D/E/F)", "C"),
            ("local_name", "Local", "Atelier"),
            ("local_length", "Longueur du local (m)", 10.0),
            ("local_width", "Largeur du local (m)", 8.0),
            ("local_height", "Hauteur du local (m)", 3.5),
        )
        super().__init__(
            "Projet et recepteurs", fields, self.add_receiver,
            action_label="Ajouter le recepteur", **kwargs,
        )
        controls = [
            ("Sauvegarder le projet", self.save),
            ("Charger le fichier", self.load),
            ("Supprimer le dernier recepteur", self.remove_last_receiver),
            ("Ajouter un local", self.add_local),
        ]
        for caption, callback in controls:
            button = Button(text=caption, size_hint_y=None, height=44)
            button.bind(on_release=lambda _button, action=callback: action())
            self.main_layout.add_widget(button)
        self.receiver_summary = Label(
            text="", size_hint_y=None, height=128, halign="left", valign="middle",
        )
        self.receiver_summary.bind(
            size=lambda widget, size: setattr(widget, "text_size", (size[0] - 16, None))
        )
        self.main_layout.add_widget(self.receiver_summary)
        self._refresh_receivers()

    def _apply_project_fields(self):
        name = self.value("project_name")
        if not name:
            raise ValueError("Le nom du projet est obligatoire")
        voltage = self.number("voltage")
        phase_voltage = self.number("phase_voltage")
        frequency = self.number("frequency")
        if min(voltage, phase_voltage, frequency) <= 0:
            raise ValueError("Tensions et frequence doivent etre positives")
        self.project.name = name
        self.project.system_voltage_v = voltage
        self.project.phase_voltage_v = phase_voltage
        self.project.frequency_hz = frequency

    def add_receiver(self):
        self._apply_project_fields()
        quantity = self.integer("quantity")
        power = self.number("power")
        pf = self.number("power_factor")
        efficiency = self.number("efficiency")
        ku = self.number("utilization")
        ks = self.number("simultaneity")
        reserve = self.number("reserve")
        if quantity <= 0 or power < 0:
            raise ValueError("Quantite positive et puissance non negative requises")
        if not 0 < pf <= 1 or not 0 < efficiency <= 1:
            raise ValueError("cos phi et rendement doivent etre dans ]0, 1]")
        if min(ku, ks, reserve) < 0:
            raise ValueError("Les facteurs Ku, Ks et reserve doivent etre positifs ou nuls")
        phases = self.integer("cable_phases")
        cable_length = self.number("cable_length")
        cable_section = self.number("cable_section")
        breaker_rating = self.number("breaker_rating")
        material = self.value("cable_material").lower()
        protection_type = self.value("protection_type").lower()
        curve = self.value("breaker_curve").upper()
        installation_mode = self.value("installation_mode").upper()
        if phases not in (1, 3) or min(cable_length, cable_section, breaker_rating) <= 0:
            raise ValueError("Phases, longueur, section et calibre de protection invalides")
        if material not in ("cu", "al") or protection_type not in ("disjoncteur", "fusible"):
            raise ValueError("Materiau ou type de protection invalide")
        if curve not in ("B", "C", "D") or installation_mode not in ("B", "C", "D", "E", "F"):
            raise ValueError("Courbe de disjoncteur ou mode de pose invalide")
        name = self.value("receiver_name")
        if not name:
            raise ValueError("Le nom du recepteur est obligatoire")
        nonlinear = self.value("nonlinear").lower() in ("oui", "yes", "true", "1")
        receiver = Receiver(
            name=name,
            quantity=quantity,
            power_kw=power,
            power_factor=pf,
            efficiency=efficiency,
            utilization_factor=ku,
            simultaneity_factor=ks,
            reserve_factor=reserve,
            criticality=self.value("criticality") or "Normal",
            nonlinear=nonlinear,
        )
        cable = Cable(
            name=name,
            phases=phases,
            length_m=cable_length,
            section_mm2=cable_section,
            material=material.upper(),
            installation_mode=installation_mode,
        )
        self.project.receivers.append(receiver)
        self.project.departs.append(Depart(
            name=name,
            receiver=receiver,
            cable=cable,
            breaker_rating_a=breaker_rating,
            breaker_curve=curve,
            protection_type=protection_type,
            breaker_reference=self.value("breaker_reference"),
        ))
        self._refresh_receivers()
        self.show_result(f"Recepteur et depart ajoutes. Projet: {self.project.name}")

    def add_local(self):
        self._apply_project_fields()
        name = self.value("local_name")
        length = self.number("local_length")
        width = self.number("local_width")
        height = self.number("local_height")
        if not name or min(length, width, height) <= 0:
            raise ValueError("Nom et dimensions positives requis pour le local")
        self.project.locals.append(Local(name, length, width, height))
        self._refresh_receivers()
        self.show_result(f"Local ajoute: {name}")

    def remove_last_receiver(self):
        if self.project.receivers:
            removed = self.project.receivers.pop()
            for index in range(len(self.project.departs) - 1, -1, -1):
                if self.project.departs[index].receiver.name == removed.name:
                    self.project.departs.pop(index)
                    break
            self._refresh_receivers()
            self.show_result(f"Recepteur supprime: {removed.name}")
        else:
            self.show_result("Aucun recepteur a supprimer.")

    def save(self):
        try:
            self._apply_project_fields()
            path = save_project(self.project, self.value("filename"))
        except (OSError, ValueError) as error:
            self.show_result(f"Echec de sauvegarde: {error}", compliant=False)
            return
        self.show_result(f"Projet sauvegarde: {path.name}", compliant=True)

    def load(self):
        try:
            loaded = load_project(self.value("filename"))
        except (OSError, ValueError) as error:
            self.show_result(f"Echec de chargement: {error}", compliant=False)
            return
        self.project.name = loaded.name
        self.project.system_voltage_v = loaded.system_voltage_v
        self.project.phase_voltage_v = loaded.phase_voltage_v
        self.project.frequency_hz = loaded.frequency_hz
        self.project.locals = loaded.locals
        self.project.receivers = loaded.receivers
        self.project.departs = loaded.departs
        self.form_inputs["project_name"].text = loaded.name
        self.form_inputs["voltage"].text = str(loaded.system_voltage_v)
        self.form_inputs["phase_voltage"].text = str(loaded.phase_voltage_v)
        self.form_inputs["frequency"].text = str(loaded.frequency_hz)
        self._refresh_receivers()
        self.show_result(f"Projet charge: {loaded.name}", compliant=True)

    def _refresh_receivers(self):
        rows = [
            f"{item.quantity} x {item.name}: {item.power_kw:g} kW, cos phi {item.power_factor:g}"
            for item in self.project.receivers
        ]
        locals_text = [
            f"{item.name}: {item.length:g} x {item.width:g} x {item.height:g} m"
            for item in self.project.locals
        ]
        self.receiver_summary.text = (
            "Locaux: " + ("; ".join(locals_text[-2:]) if locals_text else "(aucun)")
            + "\nRecepteurs:\n"
            + ("\n".join(rows[-3:]) if rows else "(aucun)")
        )
