"""Utilance-method lighting worksheet."""

from kivy.uix.button import Button

from core.lighting import calculate_lighting
from ui.widgets.form_screen import FormScreen


class LightingScreen(FormScreen):
    def __init__(self, project=None, **kwargs):
        self.project = project
        first_local = project.locals[0] if project is not None and project.locals else None
        fields = (
            ("length", "Longueur du local (m)", first_local.length if first_local else 10.0),
            ("width", "Largeur du local (m)", first_local.width if first_local else 8.0),
            ("height", "Hauteur sous plafond (m)", first_local.height if first_local else 3.5),
            ("useful_height", "h1 + h2, plan utile et suspension (m)", 0.8),
            ("illuminance", "Eclairement moyen demande (lx)", 500.0),
            ("utilance", "Utilance Ui (abaque)", 0.60),
            ("maintenance", "Facteur de maintenance fm", 0.80),
            ("efficiency", "Rendement optique eta", 0.90),
            ("luminaire_flux", "Flux par luminaire (lm)", 4000.0),
            ("luminaire_power", "Puissance par luminaire (kW)", 0.04),
            ("dpei", "DPEI (kW/m2)", 0.010),
            ("cm", "Coefficient Cm", 1.0),
            ("emin", "Eclairement minimal Emin (lx)", 350.0),
            ("emoy", "Eclairement moyen Emoy (lx)", 500.0),
            ("spacing", "Entraxe entre luminaires (m)", 2.5),
            ("wall_distance", "Distance au mur (m)", 1.0),
            ("dm", "Distance maximale DM (m)", 3.0),
            ("door", "Porte presente (oui/non)", "non"),
        )
        super().__init__(
            "Dimensionnement de l'eclairage", fields, self.calculate,
            **kwargs,
        )
        load_local = Button(
            text="Utiliser le premier local du projet",
            size_hint_y=None, height=44,
        )
        load_local.bind(on_release=lambda *_args: self.use_first_local())
        self.main_layout.add_widget(load_local)

    def use_first_local(self):
        if not self.project or not self.project.locals:
            self.show_result("Aucun local dans le projet.", compliant=False)
            return
        local = self.project.locals[0]
        self.form_inputs["length"].text = str(local.length)
        self.form_inputs["width"].text = str(local.width)
        self.form_inputs["height"].text = str(local.height)
        self.show_result(f"Dimensions chargees: {local.name}")

    def calculate(self):
        door = self.value("door").lower() in ("oui", "yes", "true", "1")
        result = calculate_lighting(
            length_m=self.number("length"),
            width_m=self.number("width"),
            height_m=self.number("height"),
            useful_height_m=self.number("useful_height"),
            illuminance_lx=self.number("illuminance"),
            utilance=self.number("utilance"),
            maintenance_factor=self.number("maintenance"),
            luminous_flux_lm=self.number("luminaire_flux"),
            luminaire_power_kw=self.number("luminaire_power"),
            has_door=door,
            spacing_m=self.number("spacing"),
            dm_m=self.number("dm"),
            emin_lx=self.number("emin"),
            emoy_lx=self.number("emoy"),
            dpi_area_kw_m2=self.number("dpei"),
            cm=self.number("cm"),
            luminaire_efficiency=self.number("efficiency"),
            wall_distance_m=self.number("wall_distance"),
        )
        text = (
            f"Surface utile: {result.useful_area_m2:.2f} m2 | K: {result.local_index:.2f}\n"
            f"Flux requis: {result.required_flux_lm:.0f} lm | Luminaires: {result.luminaire_count}\n"
            f"PIEI: {result.piei_kw:.2f} kW | PAEI: {result.paei_kw:.2f} kW\n"
            f"PIEI < PAEI: {'OK' if result.piei_kw < result.paei_kw else 'ALERTE'}\n"
            f"Uniformite: {'OK' if result.uniformity_check else 'ALERTE'} | "
            f"Implantation: {'OK' if result.spacing_check else 'ALERTE'}\n"
            "Resultat selon les valeurs saisies; verifier les abaques applicables."
        )
        self.show_result(text)
