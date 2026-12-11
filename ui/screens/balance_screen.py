"""Boucherot balance, power-factor correction and transformer worksheet."""

from core.compensation import compensate
from core.power_balance import receiver_powers
from core.transformer import select_transformer
from ui.widgets.form_screen import FormScreen


class BalanceScreen(FormScreen):
    def __init__(self, project=None, **kwargs):
        self.project = project
        fields = (
            ("target_pf", "Facteur de puissance cible cos phi", 0.92),
            ("transformer_type", "Technologie transfo (sec / huile)", "sec"),
            ("coupling", "Couplage transfo", "Dyn11"),
        )
        super().__init__(
            "Bilan Boucherot, compensation et transfo",
            fields, self.calculate, **kwargs,
        )
        self.calculate()

    def calculate(self):
        if self.project is None:
            self.show_result("Aucun projet charge.", compliant=False)
            return
        balance = receiver_powers(self.project.receivers)
        nonlinear = any(item.nonlinear for item in self.project.receivers)
        transformer = select_transformer(
            balance.apparent_kva,
            technology=self.value("transformer_type") or "sec",
            coupling=self.value("coupling") or "Dyn11",
        )
        compensation = compensate(
            active_kw=balance.active_kw,
            current_pf=balance.power_factor,
            target_pf=self.number("target_pf"),
            transformer_kva=transformer.power_kva,
            nonlinear=nonlinear,
        )
        self.show_result(
            f"P active: {balance.active_kw:.2f} kW | Q: {balance.reactive_kvar:.2f} kvar\n"
            f"S apparente: {balance.apparent_kva:.2f} kVA | cos phi: {balance.power_factor:.3f}\n"
            f"Batterie Qc: {compensation.capacitor_kvar:.2f} kvar "
            f"({compensation.type})\n"
            f"Transfo: {transformer.power_kva:g} kVA, {transformer.technology}, "
            f"{transformer.coupling}, Ucc {transformer.u_cc_percent:g} %\n"
            f"{compensation.message}",
        )
