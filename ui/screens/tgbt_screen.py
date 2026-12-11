"""TGBT active-power and global-current worksheet."""

from kivy.uix.label import Label

from core.power_balance import receiver_powers
from core.tgbt import calculate_tgbt
from ui.widgets.form_screen import FormScreen
from ui.widgets.single_line_canvas import SingleLineCanvas


class TgbtScreen(FormScreen):
    def __init__(self, project=None, **kwargs):
        self.project = project
        super().__init__(
            "TGBT - puissances brute et utilisee", (),
            self.calculate, **kwargs,
        )
        self.warning = Label(
            text="Schema unifilaire indicatif; verifier les protections et la selectivite.",
            size_hint_y=None, height=48,
        )
        self.main_layout.add_widget(self.warning)
        self.single_line = SingleLineCanvas(
            labels=["HTA/BT", "Disjoncteur general", "Jeu de barres", "Departs"],
            size_hint_y=None, height=100,
        )
        self.main_layout.add_widget(self.single_line)
        self.calculate()

    def calculate(self):
        if self.project is None:
            self.show_result("Aucun projet charge.", compliant=False)
            return
        balance = receiver_powers(self.project.receivers)
        result = calculate_tgbt(
            self.project.receivers,
            self.project.system_voltage_v,
            balance.power_factor,
        )
        departures = [item.name for item in self.project.departs[:2]]
        if not departures:
            departures = [item.name for item in self.project.receivers[:2]]
        extra_count = max(0, len(self.project.departs or self.project.receivers) - 2)
        labels = ["HTA/BT", "D.G.", "TGBT"] + departures
        if extra_count:
            labels.append(f"+{extra_count}")
        self.single_line.labels = labels
        self.single_line.draw()
        self.show_result(
            f"P brute installee: {result.brute_kw:.2f} kW\n"
            f"P utilisee: {result.used_kw:.2f} kW\n"
            f"Courant global estime: {result.current_a:.1f} A "
            f"(cos phi {balance.power_factor:.3f})",
        )
