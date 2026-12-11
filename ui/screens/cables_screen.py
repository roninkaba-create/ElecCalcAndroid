"""Cable-current, section and voltage-drop worksheet."""

from core.cables import maximum_protected_length, short_circuit_current, size_cable
from core.switchgear import check_protection
from ui.widgets.form_screen import FormScreen


class CablesScreen(FormScreen):
    def __init__(self, project=None, **kwargs):
        self.project = project
        voltage = project.system_voltage_v if project is not None else 400.0
        phase_voltage = project.phase_voltage_v if project is not None else 230.0
        fields = (
            ("power", "Puissance active Pn (kW)", 12.0),
            ("voltage", "Tension composee U (V)", voltage),
            ("phase_voltage", "Tension simple V (V)", phase_voltage),
            ("phases", "Nombre de phases (1 ou 3)", 3),
            ("pf", "Facteur de puissance cos phi", 0.9),
            ("efficiency", "Rendement eta", 0.9),
            ("factor_a", "Facteur a (0 = calcul automatique)", 0.0),
            ("factor_b", "Facteur d'utilisation b", 0.75),
            ("factor_c", "Facteur de simultaneite c", 1.0),
            ("factor_d", "Facteur d'extension d", 1.0),
            ("correction", "Produit des facteurs correctifs f / K", 1.0),
            ("length", "Longueur aller du cable (m)", 100.0),
            ("material", "Materiau (Cu ou Al)", "Cu"),
            ("protection", "Calibre de protection (A)", 32.0),
            ("protection_type", "Protection (disjoncteur ou fusible)", "disjoncteur"),
            ("breaker_curve", "Courbe disjoncteur (B, C ou D)", "C"),
            ("magnetic", "Seuil magnetique Im (A)", 320.0),
            ("breaking_capacity", "Pouvoir de coupure Pdc (kA)", 25.0),
            ("transformer_kva", "Puissance transfo amont (kVA)", 630.0),
            ("ucc", "Tension de court-circuit transfo Ucc (%)", 5.0),
            ("source_scc", "Puissance de court-circuit reseau (MVA)", 100.0),
            ("max_drop", "Chute de tension maximale (%)", 5.0),
        )
        super().__init__(
            "Cables - estimation de section", fields, self.calculate,
            **kwargs,
        )

    def calculate(self):
        phase_count = self.integer("phases")
        if phase_count not in (1, 3):
            raise ValueError("Le nombre de phases doit etre 1 ou 3")
        material = self.value("material")
        protection_type = self.value("protection_type").lower()
        if protection_type not in ("disjoncteur", "fusible"):
            raise ValueError("Protection: saisir disjoncteur ou fusible")
        result = size_cable(
            power_kw=self.number("power"),
            voltage_v=self.number("voltage"),
            phase_voltage_v=self.number("phase_voltage"),
            phases=phase_count,
            length_m=self.number("length"),
            power_factor=self.number("pf"),
            efficiency=self.number("efficiency"),
            factor_a=self.number("factor_a") or None,
            factor_b=self.number("factor_b"),
            factor_c=self.number("factor_c"),
            factor_d=self.number("factor_d"),
            correction_factor=self.number("correction"),
            material=material,
            protection_rating_a=self.number("protection"),
            protection_type=protection_type,
            maximum_drop_percent=self.number("max_drop"),
        )
        lmax = maximum_protected_length(
            phase_voltage_v=self.number("phase_voltage"),
            section_mm2=result.section_mm2,
            protection_rating_a=self.number("protection"),
            protection_type=protection_type,
            material=material,
            breaker_curve=self.value("breaker_curve"),
        )
        icc = short_circuit_current(
            phase_voltage_v=self.number("voltage"),
            length_m=self.number("length"),
            section_mm2=result.section_mm2,
            transformer_kva=self.number("transformer_kva"),
            u_cc_percent=self.number("ucc"),
            source_scc_mva=self.number("source_scc"),
            material=material,
        )
        protection = check_protection(
            ib_a=result.ib_a,
            rating_a=self.number("protection"),
            iz_a=result.iz_a,
            magnetic_setting_a=self.number("magnetic"),
            icc_a=icc,
            protection_type=protection_type,
        )
        pdc_ok = self.number("breaking_capacity") * 1000 >= icc
        checks_ok = (
            result.compliant and protection.thermal_ok
            and protection.short_circuit_ok and pdc_ok
        )
        text = (
            f"Depistage indicatif: {'seuils saisis satisfaits' if checks_ok else 'au moins un seuil est depasse'}\n"
            f"I_B: {result.ib_a:.2f} A | I_z estime: {result.iz_a:.1f} A\n"
            f"Section phase: {result.section_mm2:g} mm2 | Neutre: "
            f"{result.neutral_section_mm2:g} mm2 | PE: {result.pe_section_mm2:g} mm2\n"
            f"Chute: {result.voltage_drop_v:.2f} V ({result.voltage_drop_percent:.2f} %)"
            f" / limite {result.voltage_drop_limit_percent:.2f} %\n"
            f"Icc estime: {icc / 1000:.2f} kA | Pdc: "
            f"{'OK' if pdc_ok else 'INSUFFISANT'} | Im: "
            f"{'N/A' if protection_type == 'fusible' else ('OK' if protection.short_circuit_ok else 'A VERIFIER')}\n"
            f"Lmax TN estime: {lmax:.1f} m\n"
            "ATTENTION: estimation indicative, verifier les tableaux normatifs "
            "et la protection reelle avant toute installation."
        )
        self.show_result(text)
