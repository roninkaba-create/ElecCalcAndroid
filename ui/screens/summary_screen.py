"""Project summary and local PDF/Excel report export."""

from pathlib import Path

from kivy.uix.button import Button
from kivymd.app import MDApp

from core.compensation import compensate
from core.power_balance import receiver_powers
from core.tgbt import calculate_tgbt
from core.transformer import select_transformer
from exports.report_generator import generate_excel, generate_pdf
from ui.widgets.form_screen import FormScreen


class SummaryScreen(FormScreen):
    def __init__(self, project=None, **kwargs):
        self.project = project
        super().__init__(
            "Synthese de l'etude", (),
            self.refresh, action_label="Actualiser", **kwargs,
        )
        for caption, action in (
            ("Exporter PDF", self.export_pdf),
            ("Exporter Excel", self.export_excel),
        ):
            button = Button(text=caption, size_hint_y=None, height=44)
            button.bind(on_release=lambda _button, callback=action: callback())
            self.main_layout.add_widget(button)
        self.refresh()

    def on_pre_enter(self, *_args):
        self.refresh()

    def _report_values(self):
        if self.project is None:
            raise ValueError("Aucun projet charge")
        balance = receiver_powers(self.project.receivers)
        tgbt = calculate_tgbt(self.project.receivers, self.project.system_voltage_v)
        nonlinear = any(item.nonlinear for item in self.project.receivers)
        transformer = select_transformer(balance.apparent_kva)
        correction = compensate(
            balance.active_kw, balance.power_factor, 0.92,
            transformer.power_kva, nonlinear,
        )
        return {
            "Projet": self.project.name,
            "Reseau": f"{self.project.system_voltage_v:g} V / {self.project.frequency_hz:g} Hz",
            "Nombre de recepteurs": str(len(self.project.receivers)),
            "Puissance brute": f"{tgbt.brute_kw:.2f} kW",
            "Puissance utilisee": f"{tgbt.used_kw:.2f} kW",
            "Puissance reactive": f"{balance.reactive_kvar:.2f} kvar",
            "Puissance apparente": f"{balance.apparent_kva:.2f} kVA",
            "Facteur de puissance": f"{balance.power_factor:.3f}",
            "Compensation estimee": f"{correction.capacitor_kvar:.2f} kvar ({correction.type})",
            "Transformateur selectionne": f"{transformer.power_kva:g} kVA, {transformer.coupling}",
            "Reserve normative": "Verification obligatoire par un ingenieur qualifie",
        }

    def refresh(self):
        try:
            values = self._report_values()
        except ValueError as error:
            self.show_result(str(error), compliant=False)
            return
        text = "\n".join(f"{key}: {value}" for key, value in values.items())
        text += "\nAvertissement: resultats indicatifs, a verifier selon les normes en vigueur."
        self.show_result(text)

    def _export(self, format_name):
        try:
            values = self._report_values()
            app = MDApp.get_running_app()
            if app is None:
                raise RuntimeError("L'application doit etre lancee pour exporter un rapport")
            folder = Path(app.user_data_dir) / "exports"
            filename = folder / (
                "note_de_calcul.pdf" if format_name == "pdf"
                else "note_de_calcul.xlsx"
            )
            if format_name == "pdf":
                result = generate_pdf(str(filename), f"ElecCalc - {self.project.name}", values)
            else:
                result = generate_excel(str(filename), f"ElecCalc - {self.project.name}", values)
        except (OSError, RuntimeError, ValueError) as error:
            self.show_result(f"Echec de l'export: {error}", compliant=False)
            return
        self.show_result(f"Rapport exporte dans: {result}", compliant=True)

    def export_pdf(self):
        self._export("pdf")

    def export_excel(self):
        self._export("excel")
